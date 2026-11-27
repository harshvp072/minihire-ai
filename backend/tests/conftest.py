"""
Test fixtures.

Tests use an in-memory SQLite engine so they run offline without a real
Supabase/PostgreSQL connection. The app engine (which points to Supabase
in production) is replaced before any app code imports it.

Auth is bypassed by overriding get_current_user with a fake test user so
tests don't need a real Supabase JWT secret.
"""
import os

# Override env BEFORE importing any app modules.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("GEMINI_MODEL", "gemini-3.5-flash")
os.environ.setdefault("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
os.environ.setdefault("SUPABASE_JWT_SECRET", "test-secret-not-real")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# ─── In-memory SQLite test engine ────────────────────────────────────────────
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Patch app's DB module before importing app code
import app.db.database as _db_mod  # noqa: E402
_db_mod.engine = test_engine
_db_mod.SessionLocal = TestSessionLocal

# Register all models on Base.metadata
from app.db.database import Base, get_db                           # noqa: F401, E402
from app.models.candidate import Candidate                         # noqa: F401
from app.models.resume import Resume                               # noqa: F401
from app.models.skill import Skill                                 # noqa: F401
from app.models.job import Job                                     # noqa: F401
from app.models.match import CandidatePreference, JobMatchHistory  # noqa: F401
from app.core.auth import get_current_user, AuthUser               # noqa: E402
from app.main import app as fastapi_app                            # noqa: E402

# ─── Test identity ────────────────────────────────────────────────────────────
TEST_USER_ID = "test-user-uuid-00000000"
TEST_USER = AuthUser(id=TEST_USER_ID, email="test@example.com")

# ─── Dependency overrides ─────────────────────────────────────────────────────
def _test_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

def _test_get_current_user() -> AuthUser:
    """Return a fixed test user — no JWT verification in tests."""
    return TEST_USER

fastapi_app.dependency_overrides[get_db] = _test_get_db
fastapi_app.dependency_overrides[get_current_user] = _test_get_current_user

# ─── Fixtures ─────────────────────────────────────────────────────────────────
@pytest.fixture(autouse=True)
def reset_db():
    """Create all tables before each test, drop after."""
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


@pytest.fixture()
def authed_candidate(db_session):
    """Pre-create a Candidate row linked to the test user UUID."""
    c = Candidate(
        full_name="Test User",
        email="test@example.com",
        supabase_user_id=TEST_USER_ID,
    )
    db_session.add(c)
    db_session.commit()
    db_session.refresh(c)
    return c
