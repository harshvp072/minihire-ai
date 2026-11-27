"""
Resume API routes.

POST /api/resume/upload          — upload PDF, extract text, run Gemini analysis
GET  /api/resume/{candidate_id}  — fetch candidate profile (owner only)
GET  /api/resume/{candidate_id}/analysis — full analysis JSON (owner only)
PUT  /api/resume/{candidate_id}/profile  — update editable fields (owner only)

All routes require a valid Supabase JWT (Authorization: Bearer <token>).
On first upload a Candidate row is created and linked to the user's Supabase UUID.
Subsequent uploads by the same user update the existing candidate row.
"""
import json
import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.auth import AuthUser, get_current_user
from app.db.database import get_db
from app.models.candidate import Candidate
from app.models.resume import Resume
from app.models.skill import Skill
from app.schemas.resume import (
    CandidateProfileResponse,
    ParsedResume,
    ProfileUpdateRequest,
    ProfileUpdateResponse,
    ResumeUploadResponse,
    SkillSet,
)
from app.services.resume_parser import extract_pdf_text
from app.services.gemini_service import analyze_resume_with_gemini
from app.services.embedding_service import get_embedding_service
from app.utils.file_validation import validate_pdf
from app.core.security import safe_filename, file_hash

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/resume", tags=["Resume"])


@router.post("/upload", response_model=ResumeUploadResponse, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    """
    Upload a PDF resume for the authenticated user.
    - First upload: creates a new Candidate row linked to the user's Supabase UUID.
    - Subsequent uploads: replaces the resume on the same Candidate row.
    """
    content = await file.read()
    filename = safe_filename(file.filename or "resume.pdf")

    # ── Validation ────────────────────────────────────────────────────────────
    try:
        validate_pdf(content, filename)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    # ── Text extraction ───────────────────────────────────────────────────────
    try:
        raw_text = extract_pdf_text(content)
    except Exception as exc:
        logger.warning("PDF extraction failed: %s", exc)
        raise HTTPException(
            status_code=422,
            detail="Could not extract text from this PDF. "
                   "Ensure it is a text-based, unencrypted PDF.",
        )

    if not raw_text or len(raw_text.strip()) < 50:
        raise HTTPException(
            status_code=422,
            detail="The PDF appears to contain no readable text. "
                   "Image-only or scanned PDFs are not supported.",
        )

    # ── Gemini analysis ───────────────────────────────────────────────────────
    try:
        parsed: ParsedResume = await analyze_resume_with_gemini(raw_text)
    except Exception as exc:
        logger.error("Gemini analysis failed: %s", exc)
        parsed = ParsedResume()

    # ── Find or create candidate ──────────────────────────────────────────────
    candidate = (
        db.query(Candidate)
        .filter(Candidate.supabase_user_id == current_user.id)
        .first()
    )

    if candidate:
        # Update existing candidate with freshly parsed name/email
        if parsed.name:
            candidate.full_name = parsed.name
        if parsed.email:
            candidate.email = parsed.email
        # Clear old skills — will be replaced below
        db.query(Skill).filter(Skill.candidate_id == candidate.id).delete()
    else:
        # First upload — create a new candidate row
        candidate = Candidate(
            full_name=parsed.name or current_user.email or "Unknown Candidate",
            email=parsed.email or current_user.email,
            supabase_user_id=current_user.id,
        )
        db.add(candidate)
        db.flush()

    # ── Persist resume ────────────────────────────────────────────────────────
    resume = Resume(
        candidate_id=candidate.id,
        original_filename=filename,
        extracted_text=raw_text,
        parsed_data_json=parsed.model_dump_json(),
        file_hash=file_hash(content),
    )
    db.add(resume)
    db.flush()

    # ── Persist skills ────────────────────────────────────────────────────────
    _save_skills(db, candidate.id, parsed.skills)

    # ── Generate embedding ────────────────────────────────────────────────────
    try:
        emb_svc = get_embedding_service()
        profile_text = _build_profile_text(parsed)
        embedding = emb_svc.embed(profile_text)
        resume.embedding_json = json.dumps(embedding.tolist())
    except Exception as exc:
        logger.warning("Embedding generation failed (non-fatal): %s", exc)

    db.commit()
    logger.info(
        "Resume uploaded for candidate %d (user %s).", candidate.id, current_user.id
    )

    return ResumeUploadResponse(
        candidate_id=candidate.id,
        resume_id=resume.id,
        message="Resume uploaded and analysed successfully.",
        parsed_profile=parsed,
    )


@router.get("/me", response_model=CandidateProfileResponse)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    """Return the profile for the currently logged-in user."""
    candidate = _get_candidate_by_user(current_user.id, db)
    return _build_profile_response(candidate, db)


@router.get("/{candidate_id}", response_model=CandidateProfileResponse)
def get_candidate_profile(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    candidate = _get_candidate_or_404(candidate_id, db)
    _assert_owner(candidate, current_user.id)
    return _build_profile_response(candidate, db)


@router.get("/{candidate_id}/analysis")
def get_resume_analysis(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    candidate = _get_candidate_or_404(candidate_id, db)
    _assert_owner(candidate, current_user.id)

    resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate_id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found for this candidate.")

    parsed = None
    if resume.parsed_data_json:
        try:
            parsed = ParsedResume.model_validate_json(resume.parsed_data_json)
        except Exception:
            pass

    return {
        "candidate_id": candidate_id,
        "resume_id": resume.id,
        "original_filename": resume.original_filename,
        "parsed_profile": parsed,
        "has_embedding": bool(resume.embedding_json),
        "created_at": resume.created_at.isoformat(),
    }


@router.put("/{candidate_id}/profile", response_model=ProfileUpdateResponse)
def update_candidate_profile(
    candidate_id: int,
    update: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user),
):
    candidate = _get_candidate_or_404(candidate_id, db)
    _assert_owner(candidate, current_user.id)

    resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate_id)
        .order_by(Resume.created_at.desc())
        .first()
    )

    parsed = ParsedResume()
    if resume and resume.parsed_data_json:
        try:
            parsed = ParsedResume.model_validate_json(resume.parsed_data_json)
        except Exception:
            pass

    update_data = update.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(parsed, field, value)

    if update.full_name:
        candidate.full_name = update.full_name
    if update.email:
        candidate.email = update.email

    if resume:
        resume.parsed_data_json = parsed.model_dump_json()

    if update.skills:
        db.query(Skill).filter(Skill.candidate_id == candidate_id).delete()
        _save_skills(db, candidate_id, parsed.skills)

    if resume:
        try:
            emb_svc = get_embedding_service()
            profile_text = _build_profile_text(parsed)
            embedding = emb_svc.embed(profile_text)
            resume.embedding_json = json.dumps(embedding.tolist())
        except Exception as exc:
            logger.warning("Embedding regeneration failed: %s", exc)

    db.commit()
    return ProfileUpdateResponse(
        candidate_id=candidate_id,
        message="Profile updated successfully.",
        updated_profile=parsed,
    )


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _get_candidate_or_404(candidate_id: int, db: Session) -> Candidate:
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    return candidate


def _get_candidate_by_user(supabase_user_id: str, db: Session) -> Candidate:
    candidate = (
        db.query(Candidate)
        .filter(Candidate.supabase_user_id == supabase_user_id)
        .first()
    )
    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="No profile found. Please upload your resume first.",
        )
    return candidate


def _assert_owner(candidate: Candidate, supabase_user_id: str) -> None:
    """Raise 403 if the candidate does not belong to the requesting user."""
    if candidate.supabase_user_id != supabase_user_id:
        raise HTTPException(
            status_code=403, detail="You do not have permission to access this profile."
        )


def _build_profile_response(candidate: Candidate, db: Session) -> CandidateProfileResponse:
    resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate.id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    parsed = None
    if resume and resume.parsed_data_json:
        try:
            parsed = ParsedResume.model_validate_json(resume.parsed_data_json)
        except Exception:
            pass

    skills = db.query(Skill).filter(Skill.candidate_id == candidate.id).all()

    return CandidateProfileResponse(
        candidate_id=candidate.id,
        full_name=candidate.full_name,
        email=candidate.email,
        parsed_profile=parsed,
        skills_count=len(skills),
        has_embedding=bool(resume and resume.embedding_json) if resume else False,
    )


def _save_skills(db: Session, candidate_id: int, skill_set: SkillSet) -> None:
    category_map = {
        "programming_languages": skill_set.programming_languages,
        "backend": skill_set.backend,
        "frontend": skill_set.frontend,
        "databases": skill_set.databases,
        "ai_ml": skill_set.ai_ml,
        "tools": skill_set.tools,
        "soft_skills": skill_set.soft_skills,
    }
    for category, skill_list in category_map.items():
        for skill_name in skill_list:
            if skill_name and skill_name.strip():
                db.add(Skill(
                    candidate_id=candidate_id,
                    skill_name=skill_name.strip(),
                    skill_category=category,
                    confidence=1.0,
                ))


def _build_profile_text(parsed: ParsedResume) -> str:
    parts = []
    if parsed.name:
        parts.append(f"Name: {parsed.name}")
    if parsed.summary:
        parts.append(f"Summary: {parsed.summary}")
    all_skills = []
    for field in ["programming_languages", "backend", "frontend",
                  "databases", "ai_ml", "tools", "soft_skills"]:
        all_skills.extend(getattr(parsed.skills, field, []))
    if all_skills:
        parts.append("Skills: " + ", ".join(all_skills))
    for exp in parsed.experience:
        line = f"{exp.role or ''} at {exp.company or ''}"
        if exp.description:
            line += f": {exp.description}"
        parts.append(line.strip())
    for proj in parsed.projects:
        line = f"Project: {proj.name or ''}"
        if proj.description:
            line += f" - {proj.description}"
        if proj.technologies:
            line += f" ({', '.join(proj.technologies)})"
        parts.append(line)
    for edu in parsed.education:
        parts.append(f"{edu.degree or ''} from {edu.institution or ''}")
    return "\n".join(parts)
