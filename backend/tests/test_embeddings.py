"""
Tests for the embedding service.
"""
import numpy as np
import pytest


class TestEmbeddingService:
    def test_embed_returns_correct_shape(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        vec = svc.embed("Python developer with FastAPI experience")
        assert vec.shape == (384,), f"Expected (384,), got {vec.shape}"

    def test_embed_returns_float32(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        vec = svc.embed("Machine learning engineer")
        assert vec.dtype == np.float32

    def test_embed_is_normalized(self):
        """L2 norm of a normalized vector should be ~1.0."""
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        vec = svc.embed("Software engineer Python")
        norm = np.linalg.norm(vec)
        assert abs(norm - 1.0) < 1e-5, f"Expected unit norm, got {norm}"

    def test_embed_empty_text_raises(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        with pytest.raises(ValueError, match="empty"):
            svc.embed("")

    def test_embed_whitespace_only_raises(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        with pytest.raises(ValueError, match="empty"):
            svc.embed("   \n\t  ")

    def test_embed_batch_shape(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        texts = ["Python", "Java", "Machine Learning"]
        vecs = svc.embed_batch(texts)
        assert vecs.shape == (3, 384)

    def test_embed_batch_empty_raises(self):
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        with pytest.raises(ValueError):
            svc.embed_batch([])

    def test_similar_texts_closer_than_dissimilar(self):
        """Python-focused texts should be more similar to each other than to cooking."""
        from app.services.embedding_service import EmbeddingService
        svc = EmbeddingService()
        v1 = svc.embed("Python developer FastAPI backend")
        v2 = svc.embed("Python programming REST API")
        v3 = svc.embed("French cuisine cooking recipes")
        sim_related = float(np.dot(v1, v2))
        sim_unrelated = float(np.dot(v1, v3))
        assert sim_related > sim_unrelated, (
            f"Related similarity {sim_related:.3f} should exceed "
            f"unrelated {sim_unrelated:.3f}"
        )

    def test_singleton_reuses_model(self):
        from app.services.embedding_service import get_embedding_service
        svc1 = get_embedding_service()
        svc2 = get_embedding_service()
        assert svc1 is svc2
