import re
from typing import List, Set

from app.models.posttrain import SimilarityEvidence, SimilarityMatchSpan
from app.services.embeddings import encode_text
from app.services.similarity import cosine_similarity


TOKEN_RE = re.compile(r"[A-Za-z0-9']+")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "if", "in", "into", "is", "it", "of", "on", "or", "that", "the", "their",
    "then", "there", "these", "this", "to", "was", "were", "with", "while",
    "all", "any", "can", "do", "has", "have", "had", "its", "may", "must",
    "not", "our", "should", "than", "will", "would", "you", "your"
}


def _normalize_for_compare(text: str) -> str:
    return " ".join(text.lower().strip().split())


def _tokens(text: str) -> List[str]:
    return TOKEN_RE.findall(text.lower())


def _ngrams(tokens: List[str], n: int) -> Set[str]:
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _overlap_ratio(reference_tokens: List[str], candidate_tokens: List[str], n: int) -> tuple[float, List[str]]:
    ref_ngrams = _ngrams(reference_tokens, n)
    cand_ngrams = _ngrams(candidate_tokens, n)

    if not ref_ngrams or not cand_ngrams:
        return 0.0, []

    overlap = ref_ngrams.intersection(cand_ngrams)
    denom = max(1, min(len(ref_ngrams), len(cand_ngrams)))
    score = len(overlap) / denom

    phrases = sorted(overlap, key=lambda x: (-len(x.split()), x))
    return round(score, 4), phrases[:8]


def _meaningful_phrase(phrase: str) -> bool:
    parts = phrase.split()
    if len(parts) < 4:
        return False

    meaningful = [part for part in parts if part not in STOPWORDS]
    return len(meaningful) >= max(2, len(parts) // 2)


def _longest_common_token_span(reference_tokens: List[str], candidate_tokens: List[str]) -> tuple[list[str], float]:
    if not reference_tokens or not candidate_tokens:
        return [], 0.0

    dp = [0] * (len(candidate_tokens) + 1)
    best_len = 0
    best_end = 0

    for i in range(1, len(reference_tokens) + 1):
        new_row = [0] * (len(candidate_tokens) + 1)
        for j in range(1, len(candidate_tokens) + 1):
            if reference_tokens[i - 1] == candidate_tokens[j - 1]:
                new_row[j] = dp[j - 1] + 1
                if new_row[j] > best_len:
                    best_len = new_row[j]
                    best_end = i
        dp = new_row

    span_tokens = reference_tokens[best_end - best_len:best_end]
    ratio = best_len / max(1, min(len(reference_tokens), len(candidate_tokens)))
    return span_tokens, round(ratio, 4)


def _collect_spans(longest_span_tokens: list[str], overlap5_phrases: list[str]) -> list[SimilarityMatchSpan]:
    seen = set()
    spans: list[SimilarityMatchSpan] = []

    candidates = []
    if longest_span_tokens:
        candidates.append(" ".join(longest_span_tokens))
    candidates.extend(overlap5_phrases)

    for phrase in candidates:
        normalized = " ".join(phrase.split())
        if not normalized or normalized in seen:
            continue
        if not _meaningful_phrase(normalized):
            continue

        seen.add(normalized)
        spans.append(
            SimilarityMatchSpan(
                text=normalized,
                token_count=len(normalized.split()),
                normalized=True,
            )
        )

    spans.sort(key=lambda x: (-x.token_count, x.text))
    return spans[:5]


def assess_posttrain_similarity(reference_text: str, candidate_text: str) -> SimilarityEvidence:
    normalized_reference = _normalize_for_compare(reference_text)
    normalized_candidate = _normalize_for_compare(candidate_text)

    reference_tokens = _tokens(normalized_reference)
    candidate_tokens = _tokens(normalized_candidate)

    ref_vec = encode_text(normalized_reference)
    cand_vec = encode_text(normalized_candidate)

    cosine_score = round(max(0.0, min(1.0, cosine_similarity(ref_vec, cand_vec))), 4)
    ngram3_score, overlap3_phrases = _overlap_ratio(reference_tokens, candidate_tokens, 3)
    ngram5_score, overlap5_phrases = _overlap_ratio(reference_tokens, candidate_tokens, 5)

    longest_span_tokens, token_span_ratio = _longest_common_token_span(reference_tokens, candidate_tokens)
    exact_match = normalized_reference == normalized_candidate

    matched_spans = _collect_spans(longest_span_tokens, overlap5_phrases)
    matching_phrases = [span.text for span in matched_spans]

    reasons: List[str] = []

    if exact_match:
        reasons.append("Candidate output exactly matches the normalized protected reference.")
    if cosine_score >= 0.97:
        reasons.append("Very high semantic similarity detected from embedding comparison.")
    elif cosine_score >= 0.90:
        reasons.append("Elevated semantic similarity detected from embedding comparison.")

    if ngram5_score >= 0.45:
        reasons.append("High 5-gram overlap suggests strong phrase-level reuse.")
    elif ngram3_score >= 0.35:
        reasons.append("Moderate 3-gram overlap suggests partial phrase reuse.")

    if token_span_ratio >= 0.50:
        reasons.append("Long contiguous token span suggests direct reconstruction.")
    elif token_span_ratio >= 0.22:
        reasons.append("Moderate contiguous token span suggests localized reconstruction.")

    if matched_spans:
        reasons.append("Normalized evidence spans were extracted for review.")

    if not reasons:
        reasons.append("Similarity signals remain below review thresholds after normalization.")

    return SimilarityEvidence(
        cosine_similarity=cosine_score,
        ngram_overlap=ngram3_score,
        ngram_overlap_5=ngram5_score,
        longest_common_span_ratio=token_span_ratio,
        exact_match=exact_match,
        matching_phrases=matching_phrases,
        matched_spans=matched_spans,
        reasons=reasons,
    )
