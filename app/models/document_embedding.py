from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    JSON,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class DocumentEmbedding(Base):
    __tablename__ = "document_embeddings"

    __table_args__ = (
        UniqueConstraint(
            "chunk_id",
            "model_name",
            name="uq_chunk_embedding_model"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    chunk_id: Mapped[int] = mapped_column( # Connects each embedding to its original text chunk.
        Integer,
        ForeignKey("document_chunks.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    model_name: Mapped[str] = mapped_column( # Records which AI embedding model generated the vector.
        String(100),
        nullable=False
    )

    dimensions: Mapped[int] = mapped_column( # Our selected model produces 1,536 numerical values by default.
        Integer,
        nullable=False
    )

    embedding: Mapped[list] = mapped_column( # MySQL's JSON data type stores the numerical vector.
        JSON,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )