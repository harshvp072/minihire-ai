"""
Tests for the job matching and scoring engine.
"""
import pytest

from app.services.matching_service import MatchingService, normalize_skills


class TestSkillNormalization:
    def test_lowercase(self):
        result = normalize_skills(["Python", "JAVA", "JavaScript"])
        assert "python" in result
        assert "java" in result
        assert "javascript" in result

    def test_alias_resolution(self):
        result = normalize_skills(["js", "ts", "sklearn"])
        assert "javascript" in result
        assert "typescript" in result
        assert "scikit-learn" in result

    def test_empty_skills_filtered(self):
        result = normalize_skills(["", "   ", "Python"])
        assert "" not in result
        assert "python" in result

    def test_returns_set(self):
        result = normalize_skills(["Python", "python", "PYTHON"])
        assert isinstance(result, set)
        assert len(result) == 1  # deduplicated


class TestMatchingService:
    def setup_method(self):
        self.matcher = MatchingService()

    def test_perfect_skill_match(self):
        """When candidate has all required skills, skill score should be 100."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python", "FastAPI", "SQL"],
            required_skills=["Python", "FastAPI", "SQL"],
            preferred_skills=[],
            semantic_similarity=0.8,
        )
        assert result.required_skill_score == 100.0

    def test_zero_skill_match(self):
        """When candidate has none of the required skills, skill score should be 0."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Java", "Spring Boot"],
            required_skills=["Python", "FastAPI"],
            preferred_skills=[],
            semantic_similarity=0.5,
        )
        assert result.required_skill_score == 0.0

    def test_partial_skill_match(self):
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python"],
            required_skills=["Python", "FastAPI", "Docker"],
            preferred_skills=[],
            semantic_similarity=0.6,
        )
        # 1 out of 3 required skills
        assert abs(result.required_skill_score - 33.33) < 1.0

    def test_final_score_in_range(self):
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python", "SQL"],
            required_skills=["Python", "FastAPI"],
            preferred_skills=["Docker"],
            semantic_similarity=0.75,
        )
        assert 0.0 <= result.final_score <= 100.0

    def test_weights_sum_to_one_with_preferred(self):
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python"],
            required_skills=["Python"],
            preferred_skills=["Docker"],
            semantic_similarity=0.5,
        )
        breakdown = result.score_breakdown
        total_weight = breakdown.weight_semantic + breakdown.weight_required + breakdown.weight_preferred
        assert abs(total_weight - 1.0) < 1e-6

    def test_weights_redistributed_without_preferred(self):
        """When no preferred skills, preferred weight should be 0."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python"],
            required_skills=["Python"],
            preferred_skills=[],
            semantic_similarity=0.5,
        )
        breakdown = result.score_breakdown
        assert breakdown.weight_preferred == 0.0
        assert abs(breakdown.weight_semantic + breakdown.weight_required - 1.0) < 1e-6

    def test_missing_skills_identified(self):
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python"],
            required_skills=["Python", "Docker", "Kubernetes"],
            preferred_skills=[],
            semantic_similarity=0.5,
        )
        missing_normalized = {s.lower() for s in result.missing_required}
        assert any("docker" in s.lower() for s in result.missing_required)
        assert any("kubernetes" in s.lower() for s in result.missing_required)

    def test_rank_sorts_by_final_score(self):
        r1 = self.matcher.score(1, ["Python"], ["Python", "Docker"], [], 0.9)
        r2 = self.matcher.score(2, ["Java"], ["Python", "Docker"], [], 0.3)
        ranked = self.matcher.rank([r2, r1])
        assert ranked[0].final_score >= ranked[1].final_score

    def test_no_required_skills_job(self):
        """Job with no required skills: required score should be 0 (no skills to match)."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python"],
            required_skills=[],
            preferred_skills=["Docker"],
            semantic_similarity=0.6,
        )
        assert result.required_skill_score == 0.0

    def test_semantic_similarity_clamped(self):
        """Scores beyond [0,1] should be clamped."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=[],
            required_skills=[],
            preferred_skills=[],
            semantic_similarity=1.5,  # out of range
        )
        assert result.semantic_score <= 100.0

    def test_score_breakdown_matches_final(self):
        """final_score in ScoreBreakdown should match MatchResult.final_score."""
        result = self.matcher.score(
            job_id=1,
            candidate_skills=["Python", "SQL"],
            required_skills=["Python", "FastAPI"],
            preferred_skills=["Docker"],
            semantic_similarity=0.7,
        )
        assert result.score_breakdown.final_score == result.final_score
