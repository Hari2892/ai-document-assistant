import tiktoken

from langchain_text_splitters import RecursiveCharacterTextSplitter

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_page import DocumentPage
from app.models.document_chunk import DocumentChunk


def chunk_document(
    document_id: int,
    db: Session
):
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise ValueError("Document not found")

    pages = db.query(DocumentPage).filter(
        DocumentPage.document_id == document_id
    ).order_by(DocumentPage.page_number).all()

    if not pages:
        raise ValueError("No extracted text found")

    encoding = tiktoken.get_encoding("cl100k_base")

    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    generated_chunks = []
    chunk_index = 1

    try:
        # Remove previous chunks when reprocessing.
        db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document_id
        ).delete(synchronize_session=False)

        for page in pages:

            text = page.extracted_text.strip()

            if not text:
                continue

            chunks = splitter.split_text(text)

            for chunk_text in chunks:

                token_count = len(
                    encoding.encode(chunk_text)
                )

                generated_chunks.append(
                    DocumentChunk(
                        document_id=document_id,
                        page_number=page.page_number,
                        chunk_index=chunk_index,
                        chunk_text=chunk_text,
                        token_count=token_count
                    )
                )

                chunk_index += 1

        if not generated_chunks:
            raise ValueError("No chunks generated")

        db.add_all(generated_chunks)

        db.commit()

        return {
            "document_id": document_id,
            "total_pages": len(pages),
            "total_chunks": len(generated_chunks),
            "total_tokens": sum(
                chunk.token_count
                for chunk in generated_chunks
            ),
            "chunk_size": 500,
            "chunk_overlap": 100
        }

    except Exception:
        db.rollback()
        raise