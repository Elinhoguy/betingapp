"""
Service de parsing PDF bancaire avec OCR intelligent
"""
import pdfplumber
import pytesseract
from PIL import Image
import io
from typing import List, Dict, Any, Optional
from datetime import datetime
import re


class ParsedStatement:
    """Résultat du parsing d'un relevé bancaire"""
    
    def __init__(self, transactions: List[Dict], bank_name: str, ocr_used: bool = False, metadata: Dict = None):
        self.transactions = transactions
        self.bank_name = bank_name
        self.ocr_used = ocr_used
        self.metadata = metadata or {}


class SmartBankParser:
    """Parseur intelligent de relevés bancaires"""
    
    def __init__(self):
        self.tesseract_cmd = "tesseract"
        # Templates de banques connues
        self.bank_templates = {
            'chase': self._parse_chase,
            'bnp_paribas': self._parse_bnp,
            'revolut': self._parse_revolut,
            'generic': self._parse_generic
        }
    
    async def parse(self, pdf_path: str, password: Optional[str] = None) -> ParsedStatement:
        """
        Parse un fichier PDF de relevé bancaire
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            password: Mot de passe si le PDF est protégé
        
        Returns:
            ParsedStatement avec les transactions extraites
        """
        # 1. Essayer d'extraire le texte directement (PDF digital)
        text_blocks = self._extract_digital_text(pdf_path, password)
        
        # 2. Détecter si OCR nécessaire
        ocr_used = False
        if not text_blocks or len(text_blocks.strip()) < 100:
            # PDF scanné, utiliser OCR
            text_blocks = await self._extract_ocr_text(pdf_path)
            ocr_used = True
        
        # 3. Détecter la banque
        bank_name = self._detect_bank(text_blocks)
        
        # 4. Parser selon le template détecté
        parser_func = self.bank_templates.get(bank_name, self._parse_generic)
        transactions = parser_func(text_blocks)
        
        # 5. Enrichir avec catégorisation
        for tx in transactions:
            tx['category'] = self._categorize_transaction(tx['description'])
            tx['confidence'] = self._calculate_confidence(tx)
        
        return ParsedStatement(
            transactions=transactions,
            bank_name=bank_name,
            ocr_used=ocr_used,
            metadata={'page_count': self._get_page_count(pdf_path), 'has_ocr': ocr_used}
        )
    
    def _extract_digital_text(self, pdf_path: str, password: Optional[str] = None) -> str:
        """Extrait le texte d'un PDF digital"""
        try:
            text = ""
            with pdfplumber.open(pdf_path, password=password) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception:
            return ""
    
    async def _extract_ocr_text(self, pdf_path: str) -> str:
        """Extrait le texte via OCR (pour PDF scannés)"""
        # Convertir PDF en images puis OCR
        try:
            import fitz  # PyMuPDF
            
            text = ""
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                pix = page.get_pixmap()
                
                # Convertir en image PIL
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                # OCR
                page_text = pytesseract.image_to_string(img, lang='eng+fra')
                text += page_text + "\n"
            
            doc.close()
            return text
        except Exception as e:
            raise Exception(f"OCR failed: {str(e)}")
    
    def _detect_bank(self, text: str) -> str:
        """Détecte la banque à partir du texte"""
        text_lower = text.lower()
        
        if 'chase' in text_lower:
            return 'chase'
        elif 'bnp paribas' in text_lower or 'bnpparibas' in text_lower:
            return 'bnp_paribas'
        elif 'revolut' in text_lower:
            return 'revolut'
        else:
            return 'generic'
    
    def _parse_generic(self, text: str) -> List[Dict]:
        """Parseur générique pour les banques non reconnues"""
        transactions = []
        lines = text.split('\n')
        
        # Patterns communs
        date_pattern = r'\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}'
        amount_pattern = r'[\-]?[\d]+[\.|,]\d{2}'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Chercher une date
            date_match = re.search(date_pattern, line)
            if not date_match:
                continue
            
            # Chercher un montant
            amount_match = re.search(amount_pattern, line)
            if not amount_match:
                continue
            
            # Extraire les données
            date_str = date_match.group()
            amount_str = amount_match.group().replace(',', '.')
            
            try:
                amount_cents = int(float(amount_str) * 100)
            except:
                continue
            
            # Description = reste de la ligne
            description = line.replace(date_str, '').replace(amount_str, '').strip()
            
            transactions.append({
                'date': self._parse_date(date_str),
                'description': description,
                'amount_cents': abs(amount_cents),
                'debit_credit': 'D' if amount_cents < 0 else 'C',
                'currency': 'EUR'
            })
        
        return transactions
    
    def _parse_chase(self, text: str) -> List[Dict]:
        """Parseur spécifique Chase"""
        # Implémentation spécifique Chase
        return self._parse_generic(text)
    
    def _parse_bnp(self, text: str) -> List[Dict]:
        """Parseur spécifique BNP Paribas"""
        return self._parse_generic(text)
    
    def _parse_revolut(self, text: str) -> List[Dict]:
        """Parseur spécifique Revolut"""
        return self._parse_generic(text)
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse une date dans différents formats"""
        formats = [
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%d.%m.%Y',
            '%m/%d/%Y',
            '%Y-%m-%d',
            '%d/%m/%y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        # Fallback: aujourd'hui
        return datetime.utcnow().date()
    
    def _categorize_transaction(self, description: str) -> Optional[str]:
        """Catégorise une transaction basée sur la description"""
        description_lower = description.lower()
        
        # Règles de catégorisation simples
        categories = {
            'Food': ['restaurant', 'cafe', 'uber eats', 'deliveroo', 'mcdonald', 'burger'],
            'Transport': ['uber', 'lyft', 'metro', 'train', 'sncf', 'gas', 'shell', 'total'],
            'Utilities': ['edf', 'electricite', 'gaz', 'water', 'internet', 'orange', 'free'],
            'Entertainment': ['netflix', 'spotify', 'cinema', 'theatre', 'concert'],
            'Shopping': ['amazon', 'zalando', 'hm', 'zara', 'carrefour', 'leclerc'],
            'Health': ['pharmacie', 'doctor', 'medical', 'opticien'],
            'Income': ['salary', 'virement', 'transfer', 'depot'],
            'Fees': ['fee', 'commission', 'agios', 'penalite']
        }
        
        for category, keywords in categories.items():
            if any(keyword in description_lower for keyword in keywords):
                return category
        
        return 'Other'
    
    def _calculate_confidence(self, transaction: Dict) -> float:
        """Calcule un score de confiance pour l'extraction"""
        confidence = 0.5
        
        # Plus de détails = plus de confiance
        if transaction.get('merchant_name'):
            confidence += 0.2
        if transaction.get('category'):
            confidence += 0.2
        if transaction.get('reference'):
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _get_page_count(self, pdf_path: str) -> int:
        """Compte le nombre de pages du PDF"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                return len(pdf.pages)
        except:
            return 0
