from app.database.connection import Base, engine
from app.models import Document, DocumentPage, DocumentChunk


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()