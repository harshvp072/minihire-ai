"""
Pydantic schemas for resume upload, parsing, and profile editing.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


# ─── Extracted skills structure ──────────────────────────────────────────────

class SkillSet(BaseModel):
    programming_languages: List[str] = Field(default_factory=list)
    backend: List[str] = Field(default_factory=list)
    frontend: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    ai_ml: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)


class EducationEntry(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[str] = None
    gpa: Optional[str] = None


class ExperienceEntry(BaseModel):
    role: Optional[str] = None
    company: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None


class ProjectEntry(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)


# ─── Gemini-extracted candidate profile ──────────────────────────────────────

class ParsedResume(BaseModel):
    """Validated structure returned by Gemini resume analysis."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    education: List[EducationEntry] = Field(default_factory=list)
    experience: List[ExperienceEntry] = Field(default_factory=list)
    projects: List[ProjectEntry] = Field(default_factory=list)
    skills: SkillSet = Field(default_factory=SkillSet)
    certifications: List[str] = Field(default_factory=list)
    summary: Optional[str] = None


# ─── API response schemas ─────────────────────────────────────────────────────

class ResumeUploadResponse(BaseModel):
    candidate_id: int
    resume_id: int
    message: str
    parsed_profile: ParsedResume


class CandidateProfileResponse(BaseModel):
    candidate_id: int
    full_name: Optional[str]
    email: Optional[str]
    parsed_profile: Optional[ParsedResume]
    skills_count: int
    has_embedding: bool


class ProfileUpdateRequest(BaseModel):
    """Fields a user may edit after reviewing AI-extracted information."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    education: Optional[List[EducationEntry]] = None
    experience: Optional[List[ExperienceEntry]] = None
    projects: Optional[List[ProjectEntry]] = None
    skills: Optional[SkillSet] = None
    certifications: Optional[List[str]] = None
    summary: Optional[str] = None


class ProfileUpdateResponse(BaseModel):
    candidate_id: int
    message: str
    updated_profile: ParsedResume
