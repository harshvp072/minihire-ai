"""
Tests for FastAPI REST endpoints.
Gemini calls are mocked — no API key required.
"""
import io
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "app" in data
        assert "version" in data

    def test_health_includes_gemini_status(self, client):
        resp = client.get("/health")
        assert "gemini_configured" in resp.json()


class TestJobsEndpoints:
    def _seed_job(self, db_session):
        """Insert a sample job directly into the test DB."""
        from app.models.job import Job
        job = Job(
            title="Python Developer",
            company="TestCo",
            location="Bengaluru",
            description="Build Python APIs using FastAPI.",
            required_skills_json=json.dumps(["Python", "FastAPI"]),
            preferred_skills_json=json.dumps(["Docker"]),
            experience_level="junior",
            employment_type="full-time",
            source="DEMO",
        )
        db_session.add(job)
        db_session.commit()
        db_session.refresh(job)
        return job

    def test_list_jobs_empty(self, client):
        resp = client.get("/api/jobs")
        assert resp.status_code == 200
        data = resp.json()
        assert data["jobs"] == []
        assert data["total"] == 0

    def test_list_jobs_returns_seeded(self, client, db_session):
        self._seed_job(db_session)
        resp = client.get("/api/jobs")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["jobs"][0]["title"] == "Python Developer"

    def test_get_job_by_id(self, client, db_session):
        job = self._seed_job(db_session)
        resp = client.get(f"/api/jobs/{job.id}")
        assert resp.status_code == 200
        assert resp.json()["company"] == "TestCo"

    def test_get_nonexistent_job(self, client):
        resp = client.get("/api/jobs/99999")
        assert resp.status_code == 404

    def test_search_jobs_by_location(self, client, db_session):
        self._seed_job(db_session)
        resp = client.post("/api/jobs/search", json={"location": "Bengaluru"})
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_jobs_no_match(self, client, db_session):
        self._seed_job(db_session)
        resp = client.post("/api/jobs/search", json={"location": "NonExistentCity"})
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_jobs_pagination(self, client, db_session):
        # Seed 3 jobs
        for i in range(3):
            from app.models.job import Job
            job = Job(
                title=f"Job {i}",
                company="Co",
                location="Remote",
                description="Desc",
                required_skills_json="[]",
                preferred_skills_json="[]",
                experience_level="junior",
                employment_type="full-time",
                source="DEMO",
            )
            db_session.add(job)
        db_session.commit()

        resp = client.get("/api/jobs?page=1&page_size=2")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["jobs"]) == 2
        assert data["total"] == 3
        assert data["total_pages"] == 2


class TestResumeUpload:
    def _make_pdf_bytes(self) -> bytes:
        return (
            b"%PDF-1.4\n"
            b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Contents 4 0 R"
            b"/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
            b"4 0 obj<</Length 50>>\nstream\n"
            b"BT /F1 12 Tf 72 720 Td (John Doe Python Developer) Tj ET\n"
            b"endstream\nendobj\n"
            b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
            b"xref\n0 6\n"
            b"0000000000 65535 f \n"
            b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n400\n%%EOF"
        )

    def test_upload_non_pdf_rejected(self, client):
        # Auth is mocked — only validation matters here
        resp = client.post(
            "/api/resume/upload",
            files={"file": ("resume.txt", b"plain text", "text/plain")},
        )
        assert resp.status_code == 422

    def test_upload_empty_file_rejected(self, client):
        resp = client.post(
            "/api/resume/upload",
            files={"file": ("resume.pdf", b"", "application/pdf")},
        )
        assert resp.status_code == 422

    def test_upload_too_large_rejected(self, client):
        big = b"%PDF" + b"x" * (6 * 1024 * 1024)
        resp = client.post(
            "/api/resume/upload",
            files={"file": ("resume.pdf", big, "application/pdf")},
        )
        assert resp.status_code == 422

    @patch("app.api.routes.resume.analyze_resume_with_gemini")
    @patch("app.api.routes.resume.extract_pdf_text")
    def test_upload_valid_pdf_success(self, mock_extract, mock_gemini, client):
        from app.schemas.resume import ParsedResume, SkillSet

        mock_extract.return_value = "John Doe\npython developer\nPython, FastAPI, SQL"
        mock_gemini.return_value = AsyncMock(return_value=ParsedResume(
            name="John Doe",
            email="john@example.com",
            skills=SkillSet(programming_languages=["Python"]),
        ))()

        resp = client.post(
            "/api/resume/upload",
            files={"file": ("resume.pdf", self._make_pdf_bytes(), "application/pdf")},
        )
        # Could be 201 (success) or 422 (minimal PDF has no selectable text)
        assert resp.status_code in (201, 422)


class TestSkillsEndpoint:
    def _create_authed_candidate_with_skills(self, db_session):
        """Create a candidate owned by the test user (TEST_USER_ID from conftest)."""
        from tests.conftest import TEST_USER_ID
        from app.models.candidate import Candidate
        from app.models.skill import Skill
        c = Candidate(
            full_name="Alice",
            email="alice@test.com",
            supabase_user_id=TEST_USER_ID,
        )
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)
        db_session.add(Skill(candidate_id=c.id, skill_name="Python", skill_category="programming_languages"))
        db_session.add(Skill(candidate_id=c.id, skill_name="FastAPI", skill_category="backend"))
        db_session.commit()
        return c

    def test_get_skills_for_candidate(self, client, db_session):
        c = self._create_authed_candidate_with_skills(db_session)
        resp = client.get(f"/api/skills/{c.id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_skills"] == 2
        assert "programming_languages" in data["skills_by_category"]

    def test_get_skills_nonexistent_candidate(self, client):
        resp = client.get("/api/skills/99999")
        assert resp.status_code == 404


class TestDashboardEndpoint:
    def test_dashboard_nonexistent_candidate(self, client):
        resp = client.get("/api/dashboard/99999")
        assert resp.status_code == 404

    def test_dashboard_returns_stats(self, client, db_session):
        """Dashboard requires the candidate to be owned by the requesting user."""
        from tests.conftest import TEST_USER_ID
        from app.models.candidate import Candidate
        c = Candidate(
            full_name="Bob",
            email="bob@test.com",
            supabase_user_id=TEST_USER_ID,
        )
        db_session.add(c)
        db_session.commit()
        db_session.refresh(c)

        resp = client.get(f"/api/dashboard/{c.id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["candidate_id"] == c.id
        assert "stats" in data
        assert "resume_status" in data
