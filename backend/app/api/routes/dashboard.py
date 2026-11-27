"""
Dashboard API route — protected by JWT auth.

GET /api/dashboard/{candidate_id} — aggregated stats for the main dashboard
"""
import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.auth import AuthUser, get_current_user
from app.db.database import get_db
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import JobMatchHistory
from app.models.resume import Resume
from app.models.skill import Skill

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/{candidate_id}")
def get_dashboard(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    """
    Return all data needed to render the main dashboard for a candidate.
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    if candidate.supabase_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    # Resume status
    resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate_id)
        .order_by(Resume.created_at.desc())
        .first()
    )

    # Skills
    skills = db.query(Skill).filter(Skill.candidate_id == candidate_id).all()
    skills_by_category: dict[str, list[str]] = {}
    for s in skills:
        skills_by_category.setdefault(s.skill_category, []).append(s.skill_name)

    # Match history
    history = (
        db.query(JobMatchHistory)
        .filter(JobMatchHistory.candidate_id == candidate_id)
        .order_by(JobMatchHistory.created_at.desc())
        .limit(10)
        .all()
    )

    avg_score_row = (
        db.query(func.avg(JobMatchHistory.final_score))
        .filter(JobMatchHistory.candidate_id == candidate_id)
        .scalar()
    )
    avg_score = round(float(avg_score_row), 1) if avg_score_row else 0.0

    # Top recommendations from history
    top_matches = []
    seen_jobs = set()
    for h in history:
        if h.job_id in seen_jobs:
            continue
        seen_jobs.add(h.job_id)
        job = db.query(Job).filter(Job.id == h.job_id).first()
        if job:
            top_matches.append({
                "job_id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "final_score": round(h.final_score, 1),
                "matched_at": h.created_at.isoformat(),
            })

    total_jobs_in_db = db.query(Job).count()

    return {
        "candidate_id": candidate_id,
        "full_name": candidate.full_name,
        "email": candidate.email,
        "resume_status": {
            "has_resume": resume is not None,
            "has_embedding": bool(resume and resume.embedding_json),
            "filename": resume.original_filename if resume else None,
            "uploaded_at": resume.created_at.isoformat() if resume else None,
        },
        "stats": {
            "skills_identified": len(skills),
            "jobs_analyzed": len(set(h.job_id for h in history)),
            "average_match_score": avg_score,
            "total_jobs_available": total_jobs_in_db,
        },
        "skills_by_category": skills_by_category,
        "top_matches": top_matches,
    }
