"""
MiniHire AI — FastAPI application entry point.

Startup sequence:
  1. Configure logging
  2. Initialise Supabase (PostgreSQL) database — create tables if they don't exist
  3. Rebuild FAISS vector store from stored job embeddings
  4. Mount all API routers
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.database import SessionLocal
from app.db.init_db import init_db

setup_logging()
logger = logging.getLogger(__name__)
settings = get_settings()


# ─── Lifespan context (replaces deprecated on_event) ─────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────────
    logger.info("MiniHire AI starting up...")
    init_db()
    logger.info("Database tables ready.")

    try:
        db = SessionLocal()
        from app.services.vector_store import rebuild_vector_store_from_db
        rebuild_vector_store_from_db(db)
    except Exception as exc:
        logger.warning("FAISS rebuild failed (non-fatal): %s", exc)
    finally:
        db.close()

    # ── Configuration warnings ────────────────────────────────────────────────
    if not settings.gemini_api_key:
        logger.warning("GEMINI_API_KEY is not set — AI analysis and agent will be disabled.")
    if not settings.supabase_jwt_secret or settings.supabase_jwt_secret == "your-supabase-jwt-secret-here":
        logger.warning(
            "SUPABASE_JWT_SECRET is not set. "
            "Login will return 503. "
            "Get it from: Supabase Dashboard -> Project Settings -> API -> JWT Settings -> JWT Secret"
        )
    else:
        logger.info("JWT authentication configured.")

    logger.info("MiniHire AI ready on port %d.", settings.app_port)
    yield
    # ── Shutdown ─────────────────────────────────────────────────────────────
    logger.info("MiniHire AI shutting down.")


# ─── Application factory ──────────────────────────────────────────────────────

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "MiniHire AI — Intelligent Resume Analyzer and Semantic Job "
            "Recommendation Agent"
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Health endpoint ───────────────────────────────────────────────────────
    @app.get("/health", tags=["System"])
    def health():
        from app.services.vector_store import get_vector_store
        store = get_vector_store()
        jwt_configured = bool(
            settings.supabase_jwt_secret and
            settings.supabase_jwt_secret != "your-supabase-jwt-secret-here"
        )
        return {
            "status": "ok",
            "app": settings.app_name,
            "version": settings.app_version,
            "environment": settings.app_env,
            "gemini_configured": bool(settings.gemini_api_key),
            "jwt_configured": jwt_configured,
            "vector_store_ready": store.is_ready,
            "vector_store_size": store.size,
        }

    # ── API routers ───────────────────────────────────────────────────────────
    from app.api.routes.resume import router as resume_router
    from app.api.routes.jobs import router as jobs_router
    from app.api.routes.recommendations import router as rec_router
    from app.api.routes.skills import router as skills_router
    from app.api.routes.agent import router as agent_router
    from app.api.routes.dashboard import router as dashboard_router

    prefix = "/api"
    app.include_router(resume_router, prefix=prefix)
    app.include_router(jobs_router, prefix=prefix)
    app.include_router(rec_router, prefix=prefix)
    app.include_router(skills_router, prefix=prefix)
    app.include_router(agent_router, prefix=prefix)
    app.include_router(dashboard_router, prefix=prefix)

    return app


app = create_app()
