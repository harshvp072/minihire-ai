"""
Tests for the FAISS vector store.
"""
import numpy as np
import pytest

from app.services.vector_store import VectorStore


def _random_unit_vec(dim: int = 384) -> np.ndarray:
    v = np.random.randn(dim).astype(np.float32)
    return v / np.linalg.norm(v)


class TestVectorStore:
    def test_empty_store_not_ready(self):
        store = VectorStore()
        assert not store.is_ready
        assert store.size == 0

    def test_search_empty_returns_empty_list(self):
        store = VectorStore()
        result = store.search(_random_unit_vec(), top_k=5)
        assert result == []

    def test_rebuild_with_jobs(self):
        store = VectorStore()
        pairs = [(1, _random_unit_vec()), (2, _random_unit_vec()), (3, _random_unit_vec())]
        store.rebuild(pairs)
        assert store.is_ready
        assert store.size == 3

    def test_add_single_job(self):
        store = VectorStore()
        store.add_job(42, _random_unit_vec())
        assert store.size == 1
        assert store.is_ready

    def test_search_returns_correct_top_k(self):
        store = VectorStore()
        for i in range(10):
            store.add_job(i + 1, _random_unit_vec())
        results = store.search(_random_unit_vec(), top_k=5)
        assert len(results) == 5

    def test_search_returns_job_ids_and_scores(self):
        store = VectorStore()
        store.add_job(100, _random_unit_vec())
        results = store.search(_random_unit_vec(), top_k=1)
        assert len(results) == 1
        job_id, score = results[0]
        assert isinstance(job_id, int)
        assert isinstance(score, float)

    def test_scores_in_valid_range(self):
        """Cosine similarity for unit vectors is in [-1, 1]."""
        store = VectorStore()
        for i in range(5):
            store.add_job(i + 1, _random_unit_vec())
        query = _random_unit_vec()
        results = store.search(query, top_k=5)
        for _, score in results:
            assert -1.1 <= score <= 1.1

    def test_nearest_neighbor_found(self):
        """The closest vector to itself should have score ~1.0."""
        store = VectorStore()
        v = _random_unit_vec()
        store.add_job(1, v)
        for i in range(9):
            store.add_job(i + 2, _random_unit_vec())
        results = store.search(v, top_k=1)
        assert len(results) == 1
        job_id, score = results[0]
        assert job_id == 1
        assert score > 0.99

    def test_rebuild_clears_old_data(self):
        store = VectorStore()
        store.add_job(1, _random_unit_vec())
        store.add_job(2, _random_unit_vec())
        # Rebuild with only one job
        store.rebuild([(99, _random_unit_vec())])
        assert store.size == 1
        results = store.search(_random_unit_vec(), top_k=5)
        assert results[0][0] == 99

    def test_top_k_limited_by_index_size(self):
        store = VectorStore()
        store.add_job(1, _random_unit_vec())
        store.add_job(2, _random_unit_vec())
        # Request more than available
        results = store.search(_random_unit_vec(), top_k=10)
        assert len(results) == 2

    def test_wrong_dimension_raises(self):
        store = VectorStore(dim=384)
        wrong_dim = np.random.randn(128).astype(np.float32)
        with pytest.raises(ValueError, match="dimension"):
            store.add_job(1, wrong_dim)
