"""
Skills API routes — protected by JWT auth.

GET  /api/skills/{candidate_id}   — candidate's skill list by category
POST /api/skills/gap-analysis     — gap analysis against a job
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import AuthUser, get_current_user
from app.db.database import get_db
from app.models.candidate import Candidate
from app.models.skill import Skill
from app.schemas.recommendation import SkillGapRequest, SkillGapResponse
from app.services.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/skills", tags=["Skills"])


@router.get("/{candidate_id}")
def get_candidate_skills(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    if candidate.supabase_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    skills = db.query(Skill).filter(Skill.candidate_id == candidate_id).all()
    grouped: dict[str, list[str]] = {}
    for skill in skills:
        grouped.setdefault(skill.skill_category, []).append(skill.skill_name)

    return {
        "candidate_id": candidate_id,
        "total_skills": len(skills),
        "skills_by_category": grouped,
    }


@router.post("/gap-analysis", response_model=SkillGapResponse)
async def gap_analysis(
    request: SkillGapRequest,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    candidate = db.query(Candidate).filter(Candidate.id == request.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    if candidate.supabase_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    svc = RecommendationService(db)
    try:
        return await svc.analyze_single_match(
            request.candidate_id, request.job_id, gap_only=True
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
