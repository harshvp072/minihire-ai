"""
FAISS vector store for semantic job search.

Design:
- Uses IndexFlatIP (inner product) on L2-normalized vectors, which is
  equivalent to cosine similarity search.
- Maintained as an in-memory index rebuilt from SQLite at startup.
- Thread-safe reads for single-process deployments.
- Limitations (documented):
  * Index lives in memory — restarting the server rebuilds it from the DB.
  * Not suitable for multi-process deployments without shared memory or
    an external vector DB (e.g., Qdrant, Weaviate). For this scale,
    rebuilding from SQLite at startup is fast and reliable.
  * Adding a job requires calling add_job() AND committing to SQLite;
    the index and DB IDs must be kept in sync.

Index-to-DB-ID mapping:
  FAISS positions (0, 1, 2 …) are mapped to job_ids via self._job_ids list.
  Never assume FAISS position == job_id.
"""
import json
import logging
from threading import Lock
from typing import Optional

import faiss
import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_DIM = settings.embedding_dim  # 384


class VectorStore:
    """
    In-memory FAISS index keyed by job database IDs.

    Workflow:
      1. At app startup: rebuild_from_jobs(jobs_with_embeddings)
      2. When a new job is added: add_job(job_id, embedding)
      3. At search time: search(query_embedding, top_k)
    """

    def __init__(self, dim: int = _DIM) -> None:
        self._dim = dim
        self._index: Optional[faiss.Index] = None
        self._job_ids: list[int] = []  # parallel list; position → job_id
        self._lock = Lock()

    # ── Build / rebuild ───────────────────────────────────────────────────────

    def rebuild(self, job_id_embedding_pairs: list[tuple[int, np.ndarray]]) -> None:
        """
        Rebuild the index from scratch.

        Args:
            job_id_embedding_pairs: List of (job_id, embedding) tuples.
                Embeddings must be float32 L2-normalized vectors of shape (dim,).
        """
        with self._lock:
            self._index = faiss.IndexFlatIP(self._dim)
            self._job_ids = []

            if not job_id_embedding_pairs:
                logger.info("Vector store rebuilt (empty — no jobs with embeddings).")
                return

            ids, vecs = zip(*job_id_embedding_pairs)
            matrix = np.vstack(vecs).astype(np.float32)

            if matrix.shape[1] != self._dim:
                raise ValueError(
                    f"Embedding dimension mismatch: expected {self._dim}, "
                    f"got {matrix.shape[1]}."
                )

            self._index.add(matrix)  # type: ignore[attr-defined]
            self._job_ids = list(ids)

            logger.info(
                "Vector store rebuilt with %d job embeddings.", len(self._job_ids)
            )

    def add_job(self, job_id: int, embedding: np.ndarray) -> None:
        """Add a single job embedding to the live index."""
        vec = embedding.astype(np.float32).reshape(1, -1)
        if vec.shape[1] != self._dim:
            raise ValueError(
                f"Embedding dimension mismatch: expected {self._dim}, "
                f"got {vec.shape[1]}."
            )
        with self._lock:
            if self._index is None:
                self._index = faiss.IndexFlatIP(self._dim)
            self._index.add(vec)  # type: ignore[attr-defined]
            self._job_ids.append(job_id)
        logger.debug("Added job_id=%d to vector store.", job_id)

    # ── Search ────────────────────────────────────────────────────────────────

    def search(
        self, query_embedding: np.ndarray, top_k: int = 10
    ) -> list[tuple[int, float]]:
        """
        Find the top-k most similar jobs.

        Args:
            query_embedding: L2-normalized float32 vector of shape (dim,).
            top_k: Number of results to return.

        Returns:
            List of (job_id, cosine_similarity_score) tuples, highest first.
            Similarity scores are in [0.0, 1.0] for normalized vectors.

        Returns [] if the index is empty.
        """
        with self._lock:
            if self._index is None or len(self._job_ids) == 0:
                logger.warning("Vector store is empty — no results returned.")
                return []

            k = min(top_k, len(self._job_ids))
            query = query_embedding.astype(np.float32).reshape(1, -1)

            scores, indices = self._index.search(query, k)  # type: ignore[attr-defined]

            results: list[tuple[int, float]] = []
            for idx, score in zip(indices[0], scores[0]):
                if idx < 0 or idx >= len(self._job_ids):
                    continue  # FAISS returns -1 for padded results
                results.append((self._job_ids[idx], float(score)))

            return results

    # ── State ─────────────────────────────────────────────────────────────────

    @property
    def size(self) -> int:
        return len(self._job_ids)

    @property
    def is_ready(self) -> bool:
        return self._index is not None and len(self._job_ids) > 0


# ─── Global singleton ─────────────────────────────────────────────────────────

_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Return the global VectorStore singleton (created lazily)."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


def rebuild_vector_store_from_db(db_session) -> None:
    """
    Rebuild the global FAISS index from all jobs in the database
    that have stored embeddings.

    Call this at application startup.
    """
    from app.models.job import Job

    jobs = db_session.query(Job).filter(Job.embedding_json.isnot(None)).all()

    pairs: list[tuple[int, np.ndarray]] = []
    for job in jobs:
        try:
            vec = np.array(json.loads(job.embedding_json), dtype=np.float32)
            pairs.append((job.id, vec))
        except Exception as exc:
            logger.warning("Skipping job_id=%d — bad embedding: %s", job.id, exc)

    get_vector_store().rebuild(pairs)
