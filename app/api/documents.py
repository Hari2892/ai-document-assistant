from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.document import DocumentResponse
from app.services.document_service import upload_document
from app.services.pdf_service import extract_pdf_text
from app.services.chunking_service import chunk_document


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=201
)
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return await upload_document(file, db)

@router.post("/{document_id}/extract")
def extract_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    return extract_pdf_text(document_id, db)

@router.post("/{document_id}/chunk")
def chunk_document_endpoint(
    document_id: int,
    db: Session = Depends(get_db)
):
    return chunk_document(document_id, db)