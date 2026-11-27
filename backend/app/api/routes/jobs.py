"""
Jobs API routes.

GET  /api/jobs            — paginated job listing with optional filters
GET  /api/jobs/{job_id}   — single job detail
POST /api/jobs/search     — structured job search
"""
import json
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.job import Job
from app.schemas.job import JobListResponse, JobResponse, JobSearchRequest

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("", response_model=JobListResponse)
def list_jobs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    location: Optional[str] = Query(default=None),
    experience_level: Optional[str] = Query(default=None),
    employment_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List all jobs with optional filters and pagination."""
    q = db.query(Job)

    if location:
        q = q.filter(Job.location.ilike(f"%{location}%"))
    if experience_level:
        q = q.filter(Job.experience_level == experience_level.lower())
    if employment_type:
        q = q.filter(Job.employment_type == employment_type.lower())

    total = q.count()
    jobs_orm = q.order_by(Job.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return JobListResponse(
        jobs=[_orm_to_response(j) for j in jobs_orm],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),  # ceiling division
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve a single job by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return _orm_to_response(job)


@router.post("/search", response_model=JobListResponse)
def search_jobs(request: JobSearchRequest, db: Session = Depends(get_db)):
    """
    Structured job search by keyword, skills, location, and experience level.
    Returns paginated results.
    """
    q = db.query(Job)

    if request.query:
        term = f"%{request.query}%"
        q = q.filter(
            or_(
                Job.title.ilike(term),
                Job.description.ilike(term),
                Job.company.ilike(term),
            )
        )

    if request.location:
        q = q.filter(Job.location.ilike(f"%{request.location}%"))

    if request.experience_level:
        q = q.filter(Job.experience_level == request.experience_level.lower())

    if request.employment_type:
        q = q.filter(Job.employment_type == request.employment_type.lower())

    if request.skills:
        # Filter jobs that mention at least one of the requested skills
        for skill in request.skills:
            q = q.filter(
                or_(
                    Job.required_skills_json.ilike(f"%{skill}%"),
                    Job.preferred_skills_json.ilike(f"%{skill}%"),
                )
            )

    total = q.count()
    page = request.page
    page_size = request.page_size
    jobs_orm = q.order_by(Job.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return JobListResponse(
        jobs=[_orm_to_response(j) for j in jobs_orm],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, -(-total // page_size)),
    )


# ─── Helper ───────────────────────────────────────────────────────────────────

def _orm_to_response(job: Job) -> JobResponse:
    return JobResponse(
        id=job.id,
        title=job.title,
        company=job.company,
        location=job.location,
        description=job.description,
        required_skills=_load_json_list(job.required_skills_json),
        preferred_skills=_load_json_list(job.preferred_skills_json),
        experience_level=job.experience_level,
        employment_type=job.employment_type,
        application_url=job.application_url,
        source=job.source,
        created_at=job.created_at,
    )


def _load_json_list(raw: str | None) -> list:
    if not raw:
        return []
    try:
        return json.loads(raw)
    except Exception:
        return []
