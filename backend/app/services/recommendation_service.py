"""
Recommendation orchestration service.

Coordinates:
  1. Candidate embedding retrieval
  2. FAISS semantic search
  3. Deterministic scoring (MatchingService)
  4. Gemini explanation (optional)
  5. Persistence to job_match_history
"""
import json
import logging
from typing import Optional

import numpy as np
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import JobMatchHistory
from app.models.resume import Resume
from app.models.skill import Skill
from app.schemas.recommendation import (
    JobRecommendation,
    MatchAnalysisResponse,
    RecommendationResponse,
    ScoreBreakdown,
    SkillGapResponse,
)
from app.services.embedding_service import get_embedding_service
from app.services.gemini_service import explain_job_match, get_learning_suggestions
from app.services.matching_service import MatchingService, MatchResult
from app.services.vector_store import get_vector_store, rebuild_vector_store_from_db
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class RecommendationService:
    def __init__(self, db: Session) -> None:
        self._db = db
        self._matcher = MatchingService()

    async def get_recommendations(
        self, candidate_id: int, force_refresh: bool = False
    ) -> RecommendationResponse:
        """
        Generate ranked job recommendations for a candidate.

        Steps:
          1. Load candidate embedding.
          2. Ensure FAISS index is populated.
          3. Run semantic search.
          4. Score all retrieved jobs deterministically.
          5. Get Gemini explanations for top results.
          6. Persist to job_match_history.
        """
        resume, candidate_embedding = self._get_candidate_embedding(candidate_id)
        candidate_skills = self._get_candidate_skills(candidate_id)

        # Ensure FAISS is populated
        store = get_vector_store()
        if not store.is_ready:
            rebuild_vector_store_from_db(self._db)

        if not store.is_ready:
            raise ValueError(
                "No jobs with embeddings found in the database. "
                "Run the seed script: python scripts/seed_jobs.py"
            )

        # Semantic search — over-fetch so ranking has enough candidates
        raw_results = store.search(candidate_embedding, top_k=settings.faiss_search_k)
        if not raw_results:
            raise ValueError("Semantic search returned no results.")

        # Score each retrieved job
        match_results: list[tuple[MatchResult, Job]] = []
        for job_id, semantic_sim in raw_results:
            job = self._db.query(Job).filter(Job.id == job_id).first()
            if not job:
                continue

            req_skills = json.loads(job.required_skills_json or "[]")
            pref_skills = json.loads(job.preferred_skills_json or "[]")

            result = self._matcher.score(
                job_id=job.id,
                candidate_skills=candidate_skills,
                required_skills=req_skills,
                preferred_skills=pref_skills,
                semantic_similarity=semantic_sim,
            )
            match_results.append((result, job))

        # Sort and take top N
        match_results.sort(key=lambda x: x[0].final_score, reverse=True)
        top_results = match_results[: settings.top_k_recommendations]

        # Build recommendation objects with Gemini explanations
        recommendations: list[JobRecommendation] = []
        candidate_summary = self._build_candidate_summary(candidate_id, resume)

        for match_result, job in top_results:
            explanation = await self._get_explanation(
                candidate_summary, job, match_result
            )
            rec = JobRecommendation(
                job_id=job.id,
                title=job.title,
                company=job.company,
                location=job.location,
                experience_level=job.experience_level,
                employment_type=job.employment_type,
                required_skills=json.loads(job.required_skills_json or "[]"),
                preferred_skills=json.loads(job.preferred_skills_json or "[]"),
                score_breakdown=match_result.score_breakdown,
                matched_skills=match_result.matched_required + match_result.matched_preferred,
                missing_skills=match_result.missing_required,
                ai_explanation=explanation.get("summary"),
                application_url=job.application_url,
            )
            recommendations.append(rec)
            self._persist_match(candidate_id, job.id, match_result, explanation)

        self._db.commit()

        return RecommendationResponse(
            candidate_id=candidate_id,
            recommendations=recommendations,
            total_jobs_analyzed=len(raw_results),
        )

    async def analyze_single_match(
        self,
        candidate_id: int,
        job_id: int,
        gap_only: bool = False,
    ) -> MatchAnalysisResponse | SkillGapResponse:
        """Deep analysis between one candidate and one job."""
        _, candidate_embedding = self._get_candidate_embedding(candidate_id)
        candidate_skills = self._get_candidate_skills(candidate_id)

        job = self._db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found.")

        # Get semantic similarity
        job_embedding = self._get_job_embedding(job)
        if job_embedding is not None:
            semantic_sim = float(np.dot(candidate_embedding, job_embedding))
        else:
            semantic_sim = 0.0

        req_skills = json.loads(job.required_skills_json or "[]")
        pref_skills = json.loads(job.preferred_skills_json or "[]")

        match_result = self._matcher.score(
            job_id=job.id,
            candidate_skills=candidate_skills,
            required_skills=req_skills,
            preferred_skills=pref_skills,
            semantic_similarity=semantic_sim,
        )

        if gap_only:
            suggestions = await get_learning_suggestions(match_result.missing_required)
            coverage = match_result.score_breakdown.required_skill_score
            return SkillGapResponse(
                candidate_id=candidate_id,
                job_id=job_id,
                job_title=job.title,
                total_candidate_skills=len(candidate_skills),
                matched_required_skills=match_result.matched_required,
                missing_required_skills=match_result.missing_required,
                matched_preferred_skills=match_result.matched_preferred,
                missing_preferred_skills=match_result.missing_preferred,
                learning_suggestions=suggestions,
                coverage_percent=round(coverage, 1),
            )

        # Full analysis with Gemini
        resume = (
            self._db.query(Resume)
            .filter(Resume.candidate_id == candidate_id)
            .order_by(Resume.created_at.desc())
            .first()
        )
        candidate_summary = self._build_candidate_summary(candidate_id, resume)
        explanation = await self._get_explanation(candidate_summary, job, match_result)

        self._persist_match(candidate_id, job_id, match_result, explanation)
        self._db.commit()

        return MatchAnalysisResponse(
            candidate_id=candidate_id,
            job_id=job_id,
            job_title=job.title,
            company=job.company,
            score_breakdown=match_result.score_breakdown,
            matched_skills=match_result.matched_required + match_result.matched_preferred,
            missing_skills=match_result.missing_required + match_result.missing_preferred,
            summary=explanation.get("summary"),
            strengths=explanation.get("strengths", []),
            improvement_suggestions=explanation.get("improvement_suggestions", []),
            reasoning=explanation.get("reasoning"),
        )

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _get_candidate_embedding(
        self, candidate_id: int
    ) -> tuple[Resume, np.ndarray]:
        resume = (
            self._db.query(Resume)
            .filter(Resume.candidate_id == candidate_id)
            .order_by(Resume.created_at.desc())
            .first()
        )
        if not resume:
            raise ValueError("No resume found. Please upload a resume first.")
        if not resume.embedding_json:
            raise ValueError(
                "Resume embedding not found. "
                "Re-upload your resume to generate an embedding."
            )
        vec = np.array(json.loads(resume.embedding_json), dtype=np.float32)
        return resume, vec

    def _get_candidate_skills(self, candidate_id: int) -> list[str]:
        skills = (
            self._db.query(Skill)
            .filter(Skill.candidate_id == candidate_id)
            .all()
        )
        return [s.skill_name for s in skills]

    def _get_job_embedding(self, job: Job) -> np.ndarray | None:
        if not job.embedding_json:
            return None
        try:
            return np.array(json.loads(job.embedding_json), dtype=np.float32)
        except Exception:
            return None

    def _build_candidate_summary(
        self, candidate_id: int, resume: Resume | None
    ) -> str:
        skills = self._get_candidate_skills(candidate_id)
        parts = [f"Skills: {', '.join(skills[:30])}"]
        if resume and resume.parsed_data_json:
            try:
                from app.schemas.resume import ParsedResume
                parsed = ParsedResume.model_validate_json(resume.parsed_data_json)
                if parsed.summary:
                    parts.insert(0, parsed.summary)
                for exp in parsed.experience[:3]:
                    if exp.role:
                        parts.append(f"{exp.role} at {exp.company or 'Unknown'}")
            except Exception:
                pass
        return "\n".join(parts)

    async def _get_explanation(
        self, candidate_summary: str, job: Job, match_result: MatchResult
    ) -> dict:
        try:
            return await explain_job_match(
                candidate_summary=candidate_summary,
                job_description=job.description[:2000],
                matched_skills=match_result.matched_required,
                missing_skills=match_result.missing_required,
                final_score=match_result.final_score,
            )
        except Exception as exc:
            logger.warning("Explanation failed for job %d: %s", job.id, exc)
            return {
                "summary": f"Match score: {match_result.final_score:.0f}/100.",
                "strengths": match_result.matched_required[:3],
                "matched_skills": match_result.matched_required,
                "missing_skills": match_result.missing_required,
                "improvement_suggestions": [],
                "reasoning": "AI explanation unavailable.",
            }

    def _persist_match(
        self,
        candidate_id: int,
        job_id: int,
        match_result: MatchResult,
        explanation: dict,
    ) -> None:
        # Upsert: replace existing record for this pair if present
        existing = (
            self._db.query(JobMatchHistory)
            .filter(
                JobMatchHistory.candidate_id == candidate_id,
                JobMatchHistory.job_id == job_id,
            )
            .first()
        )
        if existing:
            existing.semantic_score = match_result.semantic_score
            existing.skill_score = match_result.required_skill_score
            existing.preferred_skill_score = match_result.preferred_skill_score
            existing.final_score = match_result.final_score
            existing.analysis_json = json.dumps(explanation)
        else:
            self._db.add(JobMatchHistory(
                candidate_id=candidate_id,
                job_id=job_id,
                semantic_score=match_result.semantic_score,
                skill_score=match_result.required_skill_score,
                preferred_skill_score=match_result.preferred_skill_score,
                final_score=match_result.final_score,
                analysis_json=json.dumps(explanation),
            ))
