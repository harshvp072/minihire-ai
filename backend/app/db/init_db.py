"""
Database initialisation.
Imports all models so SQLAlchemy's metadata is populated before create_all().
"""
from app.db.database import Base, engine

# Import every model so their tables are registered on Base.metadata
from app.models.candidate import Candidate  # noqa: F401
from app.models.resume import Resume  # noqa: F401
from app.models.skill import Skill  # noqa: F401
from app.models.job import Job  # noqa: F401
from app.models.match import CandidatePreference, JobMatchHistory  # noqa: F401


def init_db() -> None:
    """Create all tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)
