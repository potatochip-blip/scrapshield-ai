from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings
from app.models.pretrain import EmbeddingResult


@lru_cache
def get_embedding_model() -> SentenceTransformer:
    settings = get_settings()
    return SentenceTransformer(settings.embedding_model, device=settings.embedding_device)


def encode_text(text: str) -> np.ndarray:
    model = get_embedding_model()
    vector = model.encode(text, normalize_embeddings=True)
    return np.asarray(vector, dtype=float)


def embedding_result(vector: np.ndarray) -> EmbeddingResult:
    settings = get_settings()
    preview = vector[:8].tolist()
    return EmbeddingResult(
        model=settings.embedding_model,
        dimensions=int(vector.shape[0]),
        vector_preview=[float(x) for x in preview],
    )
