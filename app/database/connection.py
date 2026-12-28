from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase): # Modern SQLAlchemy 2.x model declaration.
    pass


database_url = URL.create(
    drivername="mysql+pymysql",
    username=settings.DATABASE_USER,
    password=settings.DATABASE_PASSWORD,
    host=settings.DATABASE_HOST,
    port=settings.DATABASE_PORT,
    database=settings.DATABASE_NAME,
)

engine = create_engine(
    database_url,
    pool_pre_ping=True, # Helps detect stale database connections.
    echo=False
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db(): # Reusable database session dependency for FastAPI endpoints.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()