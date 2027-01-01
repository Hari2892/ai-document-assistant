from app.database.connection import Base, engine

from app.models import (
    Document,
    DocumentPage,
    DocumentChunk,
    DocumentEmbedding
)


def create_tables():
    Base.metadata.create_all(bind=engine) # creates missing tables without dropping your existing tables or records.

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()