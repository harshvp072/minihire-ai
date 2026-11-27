"""
Database initialisation.
Imports all models so SQLAlchemy's metadata is populated before create_all().
Also applies lightweight column migrations for fields added after initial deploy.
"""
import logging

from sqlalchemy import inspect, text

from app.db.database import Base, engine

# Import every model so their tables are registered on Base.metadata
from app.models.candidate import Candidate  # noqa: F401
from app.models.resume import Resume  # noqa: F401
from app.models.skill import Skill  # noqa: F401
from app.models.job import Job  # noqa: F401
from app.models.match import CandidatePreference, JobMatchHistory  # noqa: F401

logger = logging.getLogger(__name__)


def init_db() -> None:
    """Create all tables and apply any missing column migrations."""
    Base.metadata.create_all(bind=engine)
    _run_migrations()


def _run_migrations() -> None:
    """
    Idempotent column-level migrations.
    SQLAlchemy's create_all() only creates missing tables — it never adds
    columns to existing tables. This function fills that gap for columns
    added after the initial deployment.
    """
    insp = inspect(engine)

    with engine.connect() as conn:
        # ── candidates.supabase_user_id ──────────────────────────────────────
        existing_cols = {c["name"] for c in insp.get_columns("candidates")}

        if "supabase_user_id" not in existing_cols:
            logger.info("Migration: adding candidates.supabase_user_id column")
            conn.execute(text(
                "ALTER TABLE candidates ADD COLUMN supabase_user_id VARCHAR(36)"
            ))
            conn.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_candidates_supabase_user_id "
                "ON candidates(supabase_user_id)"
            ))
            conn.commit()
            logger.info("Migration complete: supabase_user_id added.")
