from pathlib import Path

from fastapi import HTTPException
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_page import DocumentPage


def extract_pdf_text(
    document_id: int,
    db: Session
):
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = Path(document.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found on server"
        )

    try:
        reader = PdfReader(str(file_path))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=422,
                detail="Encrypted PDFs are not supported"
            )

        extracted_pages = []

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):
            text = page.extract_text() or ""
            text = text.strip()

            if text:
                extracted_pages.append({
                    "page_number": page_number,
                    "extracted_text": text
                })

        if not extracted_pages:
            document.status = "needs_ocr"
            db.commit()

            raise HTTPException(
                status_code=422,
                detail="No extractable text found. OCR may be required."
            )

        # Remove previous extraction results when reprocessing.
        db.query(DocumentPage).filter(
            DocumentPage.document_id == document_id
        ).delete(synchronize_session=False)

        for page_data in extracted_pages:
            db.add(
                DocumentPage(
                    document_id=document_id,
                    page_number=page_data["page_number"],
                    extracted_text=page_data["extracted_text"]
                )
            )

        document.status = "completed"

        db.commit()

        return {
            "document_id": document_id,
            "original_filename": document.original_filename,
            "total_pages": len(reader.pages),
            "extracted_pages": len(extracted_pages),
            "total_characters": sum(
                len(page["extracted_text"])
                for page in extracted_pages
            ),
            "status": document.status
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="PDF text extraction failed"
        ) from error