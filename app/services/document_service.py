import os
import uuid

from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.models.document import Document


UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


os.makedirs(UPLOAD_DIR, exist_ok=True)


async def upload_document(
    file: UploadFile,
    db: Session
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB limit"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    stored_filename = f"{uuid.uuid4()}.pdf"

    file_path = os.path.join(
        UPLOAD_DIR,
        stored_filename
    )

    try:
        with open(file_path, "wb") as pdf_file:
            pdf_file.write(content)

        document = Document(
            original_filename=os.path.basename(file.filename),
            stored_filename=stored_filename,
            file_path=file_path,
            mime_type="application/pdf",
            file_size=len(content),
            status="uploaded"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Failed to upload document"
        )

    finally:
        await file.close()