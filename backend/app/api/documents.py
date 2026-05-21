"""
API Router pour la gestion des documents (upload, parsing, export)
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import aiofiles
import hashlib
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import Document, Transaction, User
from app.api.schemas import DocumentResponse, TransactionResponse, TransactionExport
from app.core.config import settings
from app.services.pdf_parser import SmartBankParser
from app.services.storage import StorageService
import os

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """Upload d'un fichier PDF bancaire"""
    # Vérifier le type de fichier
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Lire le contenu du fichier
    content = await file.read()
    
    # Vérifier la taille
    file_size = len(content)
    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(status_code=400, detail=f"File too large. Max {settings.MAX_FILE_SIZE_MB}MB")
    
    # Générer un hash pour détecter les doublons
    file_hash = hashlib.sha256(content).hexdigest()
    
    # Stocker le fichier
    storage = StorageService()
    file_key = f"documents/{datetime.utcnow().strftime('%Y/%m/%d')}/{file_hash}.pdf"
    await storage.upload_file(file_key, content)
    
    # Créer l'entrée en base de données
    db_doc = Document(
        user_id=None,  # Sera défini via auth
        original_filename=file.filename,
        file_key_s3=file_key,
        file_size_bytes=file_size,
        processing_status='pending',
        expires_at=datetime.utcnow() + timedelta(hours=settings.FILE_EXPIRY_HOURS),
        metadata={'file_hash': file_hash, 'content_type': file.content_type}
    )
    
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    # Lancer le parsing en background
    if background_tasks:
        background_tasks.add_task(process_document, db_doc.id, db)
    
    return db_doc


@router.get("/", response_model=List[DocumentResponse])
def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Liste les documents de l'utilisateur"""
    query = db.query(Document)
    
    if status_filter:
        query = query.filter(Document.processing_status == status_filter)
    
    documents = query.offset(skip).limit(limit).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: UUID, db: Session = Depends(get_db)):
    """Récupère les détails d'un document"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.get("/{document_id}/transactions", response_model=List[TransactionResponse])
def get_document_transactions(document_id: UUID, db: Session = Depends(get_db)):
    """Récupère les transactions extraites d'un document"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    transactions = db.query(Transaction).filter(Transaction.document_id == document_id).all()
    return transactions


@router.post("/{document_id}/export/csv")
async def export_document_csv(document_id: UUID, db: Session = Depends(get_db)):
    """Exporte les transactions en CSV"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    transactions = db.query(Transaction).filter(Transaction.document_id == document_id).all()
    
    # Générer le CSV
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['Date', 'Description', 'Amount', 'Currency', 'Category', 'Merchant'])
    
    # Rows
    for tx in transactions:
        writer.writerow([
            tx.transaction_date,
            tx.description,
            tx.amount_cents / 100,
            tx.currency,
            tx.category or '',
            tx.merchant_name or ''
        ])
    
    # Retourner le fichier
    from fastapi.responses import StreamingResponse
    
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=transactions_{document_id}.csv"}
    )


@router.post("/{document_id}/export/excel")
async def export_document_excel(document_id: UUID, db: Session = Depends(get_db)):
    """Exporte les transactions en Excel"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    transactions = db.query(Transaction).filter(Transaction.document_id == document_id).all()
    
    # Générer l'Excel avec pandas
    import pandas as pd
    import io
    
    data = []
    for tx in transactions:
        data.append({
            'Date': tx.transaction_date,
            'Value Date': tx.value_date,
            'Description': tx.description,
            'Amount': tx.amount_cents / 100,
            'Currency': tx.currency,
            'Debit/Credit': tx.debit_credit,
            'Category': tx.category or '',
            'Merchant': tx.merchant_name or '',
            'Reference': tx.reference or ''
        })
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Transactions')
    
    output.seek(0)
    
    from fastapi.responses import StreamingResponse
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=transactions_{document_id}.xlsx"}
    )


@router.delete("/{document_id}")
def delete_document(document_id: UUID, db: Session = Depends(get_db)):
    """Supprime un document et ses transactions"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Supprimer le fichier du storage
    storage = StorageService()
    await storage.delete_file(doc.file_key_s3)
    
    # Supprimer de la DB (cascade pour les transactions)
    db.delete(doc)
    db.commit()
    
    return {"message": "Document deleted successfully"}


async def process_document(document_id: UUID, db: Session):
    """Traite un document en background (parsing OCR + extraction)"""
    try:
        # Mettre à jour le statut
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return
        
        doc.processing_status = 'processing'
        db.commit()
        
        # Télécharger le fichier
        storage = StorageService()
        file_content = await storage.download_file(doc.file_key_s3)
        
        # Sauvegarder temporairement
        temp_path = f"/tmp/{document_id}.pdf"
        async with aiofiles.open(temp_path, 'wb') as f:
            await f.write(file_content)
        
        # Parser le PDF
        parser = SmartBankParser()
        parsed_data = await parser.parse(temp_path)
        
        # Extraire les transactions
        for tx_data in parsed_data.transactions:
            transaction = Transaction(
                document_id=document_id,
                transaction_date=tx_data['date'],
                value_date=tx_data.get('value_date'),
                description=tx_data['description'],
                amount_cents=tx_data['amount_cents'],
                currency=tx_data.get('currency', 'EUR'),
                debit_credit=tx_data.get('debit_credit'),
                category=tx_data.get('category'),
                category_confidence=tx_data.get('confidence'),
                merchant_name=tx_data.get('merchant'),
                payment_method=tx_data.get('payment_method'),
                reference=tx_data.get('reference')
            )
            db.add(transaction)
        
        # Mettre à jour le document
        doc.processing_status = 'completed'
        doc.bank_detected = parsed_data.bank_name
        doc.ocr_applied = parsed_data.ocr_used
        doc.metadata = {**doc.metadata, **parsed_data.metadata}
        
        db.commit()
        
        # Nettoyer le fichier temporaire
        os.remove(temp_path)
        
    except Exception as e:
        # Gérer l'erreur
        doc = db.query(Document).filter(Document.id == document_id).first()
        if doc:
            doc.processing_status = 'failed'
            doc.metadata = {**doc.metadata, 'error': str(e)}
            db.commit()
