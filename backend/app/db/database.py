"""
SQLAlchemy engine, session factory, and base model.

Database: Supabase (PostgreSQL).
The connection string is read from DATABASE_URL in the environment.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# PostgreSQL via Supabase.
# pool_pre_ping=True detects and recycles stale connections, which matters
# for Supabase's serverless pooler that closes idle connections quickly.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=settings.debug,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


def get_db():
    """
    FastAPI dependency that yields a database session and closes it
    when the request is finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
