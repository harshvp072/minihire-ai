"""
Test fixtures.

Tests use an in-memory SQLite engine so they run offline without a real
Supabase/PostgreSQL connection. The app engine (which points to Supabase
in production) is replaced before any app code imports it.

StaticPool forces all SQLAlchemy sessions onto one underlying SQLite
connection, which is required for in-memory SQLite (each new connection
would see an empty database otherwise).
"""
import os

# Override DATABASE_URL before importing any app modules.
# Using SQLite in-memory keeps tests fast, offline, and isolated.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("GEMINI_MODEL", "gemini-1.5-flash")
os.environ.setdefault("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# ─── In-memory SQLite test engine ────────────────────────────────────────────
# StaticPool + check_same_thread=False are required for SQLite in-memory only.
# This combination is NOT used in production (Supabase uses psycopg2 + pool_pre_ping).

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# ─── Patch app's DB module before importing app code ─────────────────────────
import app.db.database as _db_mod  # noqa: E402
_db_mod.engine = test_engine
_db_mod.SessionLocal = TestSessionLocal

# Register all models on Base.metadata
from app.db.database import Base, get_db               # noqa: F401, E402
from app.models.candidate import Candidate             # noqa: F401
from app.models.resume import Resume                   # noqa: F401
from app.models.skill import Skill                     # noqa: F401
from app.models.job import Job                         # noqa: F401
from app.models.match import CandidatePreference, JobMatchHistory  # noqa: F401
from app.main import app as fastapi_app                # noqa: E402


# ─── Dependency override ──────────────────────────────────────────────────────

def _test_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


fastapi_app.dependency_overrides[get_db] = _test_get_db


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def reset_db():
    """Create all tables before each test, drop them after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client():
    with TestClient(fastapi_app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture()
def db_session():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
