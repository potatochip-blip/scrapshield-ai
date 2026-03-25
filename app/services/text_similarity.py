from difflib import SequenceMatcher
import re

from app.core.config import get_settings
from app.models.pretrain import SimilaritySignals


TOKEN_RE = re.compile(r"\w+")


def _tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def _ngrams(tokens: list[str], n: int) -> set[str]:
    if not tokens:
        return set()
    if len(tokens) < n:
        return {" ".join(tokens)}
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def jaccard_similarity(text_a: str, text_b: str) -> float:
    settings = get_settings()
    n = max(2, settings.text_ngram_size)

    set_a = _ngrams(_tokens(text_a), n)
    set_b = _ngrams(_tokens(text_b), n)

    if not set_a or not set_b:
        return 0.0

    union = set_a | set_b
    if not union:
        return 0.0

    return round(len(set_a & set_b) / len(union), 4)


def longest_common_substring_ratio(text_a: str, text_b: str) -> float:
    if not text_a or not text_b:
        return 0.0

    matcher = SequenceMatcher(None, text_a, text_b, autojunk=False)
    longest = matcher.find_longest_match(0, len(text_a), 0, len(text_b)).size
    if longest == 0:
        return 0.0

    return round(longest / max(len(text_a), len(text_b)), 4)


def build_similarity_signals(
    cosine_similarity: float,
    current_text: str,
    matched_text: str,
) -> SimilaritySignals:
    if not matched_text:
        return SimilaritySignals(
            cosine_similarity=round(cosine_similarity, 4),
            jaccard_similarity=0.0,
            longest_common_substring_ratio=0.0,
            combined_similarity=round(cosine_similarity, 4),
        )

    jaccard = jaccard_similarity(current_text, matched_text)
    lcs = longest_common_substring_ratio(current_text, matched_text)

    weighted = (0.50 * cosine_similarity) + (0.30 * jaccard) + (0.20 * lcs)
    combined = round(max(cosine_similarity, weighted), 4)

    return SimilaritySignals(
        cosine_similarity=round(cosine_similarity, 4),
        jaccard_similarity=jaccard,
        longest_common_substring_ratio=lcs,
        combined_similarity=min(1.0, combined),
    )
