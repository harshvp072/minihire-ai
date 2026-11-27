"""Pydantic schemas for job recommendations and match analysis."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ScoreBreakdown(BaseModel):
    semantic_score: float = Field(description="0–100 cosine similarity score")
    required_skill_score: float = Field(description="0–100 required skill coverage")
    preferred_skill_score: float = Field(description="0–100 preferred skill coverage")
    final_score: float = Field(description="0–100 weighted composite score")
    weight_semantic: float
    weight_required: float
    weight_preferred: float


class JobRecommendation(BaseModel):
    job_id: int
    title: str
    company: str
    location: str
    experience_level: str
    employment_type: str
    required_skills: List[str]
    preferred_skills: List[str]
    score_breakdown: ScoreBreakdown
    matched_skills: List[str]
    missing_skills: List[str]
    ai_explanation: Optional[str] = None
    application_url: Optional[str] = None


class RecommendationResponse(BaseModel):
    candidate_id: int
    recommendations: List[JobRecommendation]
    total_jobs_analyzed: int


class MatchAnalysisRequest(BaseModel):
    candidate_id: int
    job_id: int


class MatchAnalysisResponse(BaseModel):
    candidate_id: int
    job_id: int
    job_title: str
    company: str
    score_breakdown: ScoreBreakdown
    matched_skills: List[str]
    missing_skills: List[str]
    summary: Optional[str] = None
    strengths: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    reasoning: Optional[str] = None
    disclaimer: str = (
        "This score is a compatibility estimate based on skill overlap and "
        "semantic similarity. It does not predict hiring outcomes."
    )


class SkillGapRequest(BaseModel):
    candidate_id: int
    job_id: int


class SkillGapResponse(BaseModel):
    candidate_id: int
    job_id: int
    job_title: str
    total_candidate_skills: int
    matched_required_skills: List[str]
    missing_required_skills: List[str]
    matched_preferred_skills: List[str]
    missing_preferred_skills: List[str]
    learning_suggestions: List[str]
    coverage_percent: float
