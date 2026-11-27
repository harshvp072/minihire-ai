"""
Embedding service using Sentence Transformers.

Model: sentence-transformers/all-MiniLM-L6-v2
Output dimension: 384
Similarity: cosine (via L2-normalized vectors + dot product)

The model is loaded once at first use and reused (singleton pattern).
Embeddings are L2-normalized so cosine similarity == dot product,
which is compatible with FAISS IndexFlatIP.
"""
import logging
from functools import lru_cache
from typing import Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmbeddingService:
    """
    Wraps a SentenceTransformer model for resume and job embedding.

    Usage:
        svc = get_embedding_service()
        vec = svc.embed("Python developer with FastAPI experience")
        # vec.shape == (384,), dtype float32, L2-normalized
    """

    def __init__(self, model_name: str = settings.embedding_model) -> None:
        self._model_name = model_name
        self._model: Optional[SentenceTransformer] = None
        logger.info("EmbeddingService initialized (model will load on first use).")

    def _load_model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info("Loading embedding model: %s", self._model_name)
            self._model = SentenceTransformer(self._model_name)
            logger.info(
                "Embedding model loaded. Dimension: %d",
                self._model.get_embedding_dimension()
                if hasattr(self._model, 'get_embedding_dimension')
                else self._model.get_sentence_embedding_dimension(),
            )
        return self._model

    def embed(self, text: str) -> np.ndarray:
        """
        Generate a normalized embedding for a single text string.

        Args:
            text: Input text to embed.

        Returns:
            L2-normalized float32 numpy array of shape (384,).

        Raises:
            ValueError: If text is empty after stripping.
        """
        if not text or not text.strip():
            raise ValueError("Cannot embed empty text.")

        model = self._load_model()
        vec: np.ndarray = model.encode(
            text,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return vec.astype(np.float32)

    def embed_batch(self, texts: list[str]) -> np.ndarray:
        """
        Generate normalized embeddings for a list of texts.

        Args:
            texts: List of non-empty text strings.

        Returns:
            Float32 array of shape (N, 384).
        """
        if not texts:
            raise ValueError("Cannot embed an empty list.")

        model = self._load_model()
        vecs: np.ndarray = model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
            batch_size=32,
        )
        return vecs.astype(np.float32)

    @property
    def dimension(self) -> int:
        m = self._load_model()
        if hasattr(m, 'get_embedding_dimension'):
            return m.get_embedding_dimension()
        return m.get_sentence_embedding_dimension()


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Return the global EmbeddingService singleton."""
    return EmbeddingService()
