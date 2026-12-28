from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.document import DocumentResponse
from app.services.document_service import upload_document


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