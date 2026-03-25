from typing import Optional

import numpy as np

from app.core.config import get_settings
from app.models.pretrain import SimilarityResult


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def assess_similarity(
    normalized_text: str,
    reference_text: Optional[str] = None,
    reference_vector: Optional[np.ndarray] = None,
    current_vector: Optional[np.ndarray] = None,
) -> SimilarityResult:
    settings = get_settings()

    exact_match = False
    similarity_score = 0.0

    if reference_text:
        exact_match = normalized_text == reference_text

    if reference_vector is not None and current_vector is not None:
        similarity_score = max(similarity_score, cosine_similarity(reference_vector, current_vector))

    if exact_match:
        similarity_score = 1.0

    if similarity_score >= settings.duplicate_similarity_threshold:
        label = "HIGH_DUPLICATION_RISK"
    elif similarity_score >= settings.review_similarity_threshold:
        label = "REVIEW_DUPLICATION_RISK"
    else:
        label = "LOW_DUPLICATION_RISK"

    return SimilarityResult(
        exact_match=exact_match,
        duplicate_risk_score=round(similarity_score, 4),
        similarity_label=label,
    )
