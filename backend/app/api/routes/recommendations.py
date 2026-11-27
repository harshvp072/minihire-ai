"""
Recommendations API routes — all protected by JWT auth.

GET  /api/recommendations/{candidate_id}         — get ranked job recommendations
POST /api/recommendations/{candidate_id}/refresh — recompute recommendations
POST /api/match/analyze                          — deep match analysis for one job
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import AuthUser, get_current_user
from app.db.database import get_db
from app.models.candidate import Candidate
from app.schemas.recommendation import (
    MatchAnalysisRequest,
    MatchAnalysisResponse,
    RecommendationResponse,
)
from app.services.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Recommendations"])


def _get_rec_service(db: Session = Depends(get_db)) -> RecommendationService:
    return RecommendationService(db)


def _require_candidate_owned(
    candidate_id: int, db: Session, user_id: str
) -> Candidate:
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    if candidate.supabase_user_id != user_id:
        raise HTTPException(status_code=403, detail="Access denied.")
    return candidate@router.get(
    "/recommendations/{candidate_id}",
    response_model=RecommendationResponse,
)
async def get_recommendations(
    candidate_id: int,
    db: Session = Depends(get_db),
    svc: RecommendationService = Depends(_get_rec_service),
    current_user: AuthUser = Depends(get_current_user),
):
    _require_candidate_owned(candidate_id, db, current_user.id)
    try:
        return await svc.get_recommendations(candidate_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error("Recommendation error for candidate %d: %s", candidate_id, exc)
        raise HTTPException(status_code=500, detail="Failed to generate recommendations.")


@router.post(
    "/recommendations/{candidate_id}/refresh",
    response_model=RecommendationResponse,
)
async def refresh_recommendations(
    candidate_id: int,
    db: Session = Depends(get_db),
    svc: RecommendationService = Depends(_get_rec_service),
    current_user: AuthUser = Depends(get_current_user),
):
    _require_candidate_owned(candidate_id, db, current_user.id)
    try:
        return await svc.get_recommendations(candidate_id, force_refresh=True)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/match/analyze", response_model=MatchAnalysisResponse)
async def analyze_match(
    request: MatchAnalysisRequest,
    db: Session = Depends(get_db),
    svc: RecommendationService = Depends(_get_rec_service),
    current_user: AuthUser = Depends(get_current_user),
):
    _require_candidate_owned(request.candidate_id, db, current_user.id)
    try:
        return await svc.analyze_single_match(request.candidate_id, request.job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.error("Match analysis error: %s", exc)
        raise HTTPException(status_code=500, detail="Match analysis failed.")


def _require_candidate(candidate_id: int, db: Session) -> None:
    if not db.query(Candidate).filter(Candidate.id == candidate_id).first():
        raise HTTPException(status_code=404, detail="Candidate not found.")
