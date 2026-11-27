"""
Job matching and ranking engine.

Scoring formula:
  Final Score = (w_sem × semantic_sim)
              + (w_req × required_skill_coverage)
              + (w_pref × preferred_skill_coverage)

where all three components are in [0, 100].

If a job has no preferred skills, the preferred weight is redistributed
proportionally across the other two components.

Skill matching:
  Skills are compared using normalized aliases to avoid false positives
  from substring matching (e.g. "SQL" should not match "NoSQL").

All scores are deterministic. Gemini only explains, never scores.
"""
import logging
import re
from dataclasses import dataclass
from typing import Optional

from app.core.config import get_settings
from app.schemas.recommendation import ScoreBreakdown

logger = logging.getLogger(__name__)
settings = get_settings()


# ─── Skill normalisation ──────────────────────────────────────────────────────

# Maps common variants to a canonical name.
_SKILL_ALIASES: dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "ml": "machine learning",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "cv": "computer vision",
    "k8s": "kubernetes",
    "tf": "tensorflow",
    "pytorch": "pytorch",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "scikit_learn": "scikit-learn",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "mssql": "microsoft sql server",
    "node": "node.js",
    "nodejs": "node.js",
    "react.js": "react",
    "vue.js": "vue",
    "angular.js": "angular",
    "springboot": "spring boot",
    "fastapi": "fastapi",
    "flask": "flask",
    "django": "django",
    "aws": "amazon web services",
    "gcp": "google cloud platform",
    "azure": "microsoft azure",
    "llm": "large language models",
    "rag": "retrieval augmented generation",
    "genai": "generative ai",
    "huggingface": "hugging face",
    "hf": "hugging face",
}


def _normalize_skill(skill: str) -> str:
    """Lowercase, strip punctuation edges, resolve known aliases."""
    s = skill.lower().strip()
    s = re.sub(r"[^\w\s\.\-\+#]", "", s)
    s = s.strip()
    return _SKILL_ALIASES.get(s, s)


def normalize_skills(skills: list[str]) -> set[str]:
    """Return a set of normalized skill names."""
    return {_normalize_skill(s) for s in skills if s and s.strip()}


# ─── Score dataclass ──────────────────────────────────────────────────────────

@dataclass
class MatchResult:
    job_id: int
    semantic_score: float        # 0–100
    required_skill_score: float  # 0–100
    preferred_skill_score: float # 0–100
    final_score: float           # 0–100
    matched_required: list[str]
    missing_required: list[str]
    matched_preferred: list[str]
    missing_preferred: list[str]
    score_breakdown: ScoreBreakdown


# ─── Scoring engine ───────────────────────────────────────────────────────────

class MatchingService:
    """
    Deterministic multi-factor job matching engine.
    """

    def __init__(self) -> None:
        self._w_sem = settings.weight_semantic
        self._w_req = settings.weight_required_skills
        self._w_pref = settings.weight_preferred_skills

    def score(
        self,
        job_id: int,
        candidate_skills: list[str],
        required_skills: list[str],
        preferred_skills: list[str],
        semantic_similarity: float,  # 0.0–1.0 from FAISS dot product
    ) -> MatchResult:
        """
        Compute composite match score for one (candidate, job) pair.

        Args:
            job_id: Database ID of the job.
            candidate_skills: All candidate skills (flat list).
            required_skills: Job's required skills.
            preferred_skills: Job's preferred skills.
            semantic_similarity: Raw cosine similarity from FAISS (0–1).

        Returns:
            MatchResult with component scores and skill lists.
        """
        # Normalize all skill sets
        cand_norm = normalize_skills(candidate_skills)
        req_norm = normalize_skills(required_skills)
        pref_norm = normalize_skills(preferred_skills)

        # Required skill coverage
        matched_req = [s for s in req_norm if s in cand_norm]
        missing_req = [s for s in req_norm if s not in cand_norm]
        req_score = (len(matched_req) / len(req_norm) * 100) if req_norm else 0.0

        # Preferred skill coverage
        matched_pref = [s for s in pref_norm if s in cand_norm]
        missing_pref = [s for s in pref_norm if s not in cand_norm]
        pref_score = (len(matched_pref) / len(pref_norm) * 100) if pref_norm else 0.0

        # Semantic score (0–100)
        sem_score = max(0.0, min(1.0, semantic_similarity)) * 100.0

        # Weight redistribution when no preferred skills
        if not pref_norm:
            total = self._w_sem + self._w_req
            w_sem = self._w_sem / total
            w_req = self._w_req / total
            w_pref = 0.0
        else:
            w_sem = self._w_sem
            w_req = self._w_req
            w_pref = self._w_pref

        final = (w_sem * sem_score) + (w_req * req_score) + (w_pref * pref_score)
        final = max(0.0, min(100.0, final))

        breakdown = ScoreBreakdown(
            semantic_score=round(sem_score, 2),
            required_skill_score=round(req_score, 2),
            preferred_skill_score=round(pref_score, 2),
            final_score=round(final, 2),
            weight_semantic=round(w_sem, 4),
            weight_required=round(w_req, 4),
            weight_preferred=round(w_pref, 4),
        )

        return MatchResult(
            job_id=job_id,
            semantic_score=round(sem_score, 2),
            required_skill_score=round(req_score, 2),
            preferred_skill_score=round(pref_score, 2),
            final_score=round(final, 2),
            matched_required=[s for s in required_skills if _normalize_skill(s) in {_normalize_skill(m) for m in matched_req}],
            missing_required=[s for s in required_skills if _normalize_skill(s) in {_normalize_skill(m) for m in missing_req}],
            matched_preferred=[s for s in preferred_skills if _normalize_skill(s) in {_normalize_skill(m) for m in matched_pref}],
            missing_preferred=[s for s in preferred_skills if _normalize_skill(s) in {_normalize_skill(m) for m in missing_pref}],
            score_breakdown=breakdown,
        )

    def rank(self, results: list[MatchResult]) -> list[MatchResult]:
        """Sort match results by final_score descending."""
        return sorted(results, key=lambda r: r.final_score, reverse=True)
