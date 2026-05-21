"""
Tests unitaires pour le parsing bancaire
"""
import pytest
from datetime import datetime, date
from app.services.pdf_parser import SmartBankParser, ParsedStatement


class TestSmartBankParser:
    """Tests pour le parseur de relevés bancaires"""
    
    @pytest.fixture
    def parser(self):
        return SmartBankParser()
    
    def test_detect_bank_chase(self, parser):
        """Test la détection de la banque Chase"""
        text = "Chase Bank Statement\nAccount: ****1234"
        bank = parser._detect_bank(text)
        assert bank == 'chase'
    
    def test_detect_bank_bnp(self, parser):
        """Test la détection de la banque BNP Paribas"""
        text = "BNP PARIBAS - Relevé de Compte"
        bank = parser._detect_bank(text)
        assert bank == 'bnp_paribas'
    
    def test_detect_bank_revolut(self, parser):
        """Test la détection de la banque Revolut"""
        text = "Revolut Ltd - Monthly Statement"
        bank = parser._detect_bank(text)
        assert bank == 'revolut'
    
    def test_detect_bank_generic(self, parser):
        """Test la détection générique quand aucune banque connue"""
        text = "Bank Statement - Unknown Bank"
        bank = parser._detect_bank(text)
        assert bank == 'generic'
    
    def test_categorize_transaction_food(self, parser):
        """Test la catégorisation Food"""
        category = parser._categorize_transaction("RESTAURANT LE GOURMET")
        assert category == 'Food'
    
    def test_categorize_transaction_transport(self, parser):
        """Test la catégorisation Transport"""
        category = parser._categorize_transaction("UBER TRIP")
        assert category == 'Transport'
    
    def test_categorize_transaction_utilities(self, parser):
        """Test la catégorisation Utilities"""
        category = parser._categorize_transaction("EDF Electricité")
        assert category == 'Utilities'
    
    def test_categorize_transaction_entertainment(self, parser):
        """Test la catégorisation Entertainment"""
        category = parser._categorize_transaction("NETFLIX SUBSCRIPTION")
        assert category == 'Entertainment'
    
    def test_categorize_transaction_other(self, parser):
        """Test la catégorisation Other (inconnu)"""
        category = parser._categorize_transaction("UNKNOWN MERCHANT XYZ")
        assert category == 'Other'
    
    def test_parse_date_french_format(self, parser):
        """Test le parsing de date format français"""
        parsed = parser._parse_date("25/12/2024")
        assert parsed == date(2024, 12, 25)
    
    def test_parse_date_iso_format(self, parser):
        """Test le parsing de date format ISO"""
        parsed = parser._parse_date("2024-12-25")
        assert parsed == date(2024, 12, 25)
    
    def test_parse_generic_transactions(self, parser):
        """Test le parsing générique de transactions"""
        text = """
        25/12/2024 RESTAURANT LE GOURMET -45.50
        26/12/2024 UBER TRIP -12.30
        27/12/2024 SALAIRE VIREMENT 2500.00
        """
        transactions = parser._parse_generic(text)
        
        assert len(transactions) >= 2
        assert transactions[0]['amount_cents'] == 4550
        assert transactions[0]['debit_credit'] == 'D'
    
    def test_calculate_confidence(self, parser):
        """Test le calcul de confiance"""
        tx_complete = {
            'description': 'Test',
            'merchant_name': 'Merchant',
            'category': 'Food',
            'reference': 'REF123'
        }
        confidence = parser._calculate_confidence(tx_complete)
        assert confidence > 0.5
        
        tx_minimal = {'description': 'Test'}
        confidence_minimal = parser._calculate_confidence(tx_minimal)
        assert confidence_minimal == 0.5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
