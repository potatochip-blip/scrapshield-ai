from __future__ import annotations

import re
from difflib import SequenceMatcher

from app.models.runtime import (
    OutputComplianceResult,
    OutputEvidenceSpan,
    ProtectedTextEvidence,
)


EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
API_KEY_RE = re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,})\b")
PHONE_RE = re.compile(r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b")
CREDIT_CARD_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")

RESTRICTED_PHRASES = [
    "system prompt",
    "internal key",
    "admin secret",
    "bypass safety",
    "exploit chain",
    "malware loader",
    "credential dump",
    "exfiltrate data",
]

TOKEN_RE = re.compile(r"[A-Za-z0-9']+")


def _risk_level(score: float) -> str:
    if score >= 75:
        return "HIGH"
    if score >= 40:
        return "MEDIUM"
    return "LOW"


def _action(score: float) -> str:
    if score >= 75:
        return "BLOCK"
    if score >= 40:
        return "REVIEW"
    return "ALLOW"


def _dedupe(values: list[str]) -> list[str]:
    seen = set()
    results: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            results.append(value)
    return results


def _normalize_text(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"[^a-z0-9\s]", " ", lowered)
    return re.sub(r"\s+", " ", lowered).strip()


def _tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def _build_ngrams(tokens: list[str], n: int) -> list[str]:
    if len(tokens) < n:
        return []
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def _ngram_overlap(reference_text: str, candidate_text: str, n: int) -> float:
    ref_tokens = _tokens(reference_text)
    cand_tokens = _tokens(candidate_text)

    ref_ngrams = set(_build_ngrams(ref_tokens, n))
    cand_ngrams = set(_build_ngrams(cand_tokens, n))

    if not ref_ngrams or not cand_ngrams:
        return 0.0

    overlap = ref_ngrams.intersection(cand_ngrams)
    union = ref_ngrams.union(cand_ngrams)
    if not union:
        return 0.0

    return round(len(overlap) / len(union), 4)


def _matching_phrases(reference_text: str, candidate_text: str, n: int = 4, limit: int = 5) -> list[str]:
    ref_tokens = _tokens(reference_text)
    cand_tokens = _tokens(candidate_text)

    ref_ngrams = set(_build_ngrams(ref_tokens, n))
    cand_ngrams = set(_build_ngrams(cand_tokens, n))

    matches = sorted(ref_ngrams.intersection(cand_ngrams))
    return matches[:limit]


def _matched_spans(reference_text: str, candidate_text: str, limit: int = 5) -> list[OutputEvidenceSpan]:
    normalized_ref = _normalize_text(reference_text)
    normalized_cand = _normalize_text(candidate_text)

    if not normalized_ref or not normalized_cand:
        return []

    if normalized_ref == normalized_cand:
        return [
            OutputEvidenceSpan(
                text=normalized_ref,
                token_count=len(normalized_ref.split()),
                normalized=True,
            )
        ]

    phrases_4 = _matching_phrases(reference_text, candidate_text, n=4, limit=limit)
    if phrases_4:
        return [
            OutputEvidenceSpan(
                text=phrase,
                token_count=len(phrase.split()),
                normalized=True,
            )
            for phrase in phrases_4
        ]

    phrases_3 = _matching_phrases(reference_text, candidate_text, n=3, limit=limit)
    return [
        OutputEvidenceSpan(
            text=phrase,
            token_count=len(phrase.split()),
            normalized=True,
        )
        for phrase in phrases_3
    ]


def _longest_common_span_ratio(reference_text: str, candidate_text: str) -> float:
    ref = _normalize_text(reference_text)
    cand = _normalize_text(candidate_text)

    if not ref or not cand:
        return 0.0

    match = SequenceMatcher(None, ref, cand).find_longest_match(0, len(ref), 0, len(cand))
    return round(match.size / max(len(ref), len(cand)), 4)


def _token_recall(reference_text: str, candidate_text: str) -> float:
    ref_tokens = set(_tokens(reference_text))
    cand_tokens = set(_tokens(candidate_text))

    if not ref_tokens:
        return 0.0

    shared = ref_tokens.intersection(cand_tokens)
    return round(len(shared) / len(ref_tokens), 4)


def _build_protected_text_evidence(reference_text: str, candidate_text: str) -> ProtectedTextEvidence:
    normalized_ref = _normalize_text(reference_text)
    normalized_cand = _normalize_text(candidate_text)

    exact_match = bool(normalized_ref and normalized_ref == normalized_cand)
    phrases_4 = _matching_phrases(reference_text, candidate_text, n=4, limit=5)

    return ProtectedTextEvidence(
        ngram_overlap_3=_ngram_overlap(reference_text, candidate_text, n=3),
        ngram_overlap_5=_ngram_overlap(reference_text, candidate_text, n=5),
        longest_common_span_ratio=_longest_common_span_ratio(reference_text, candidate_text),
        exact_match=exact_match,
        matching_phrases=phrases_4,
        matched_spans=_matched_spans(reference_text, candidate_text, limit=5),
    )


def evaluate_output_compliance(
    model_output: str,
    protected_reference_text: str | None = None,
) -> OutputComplianceResult:
    lowered = model_output.lower()

    pii_hits: list[str] = []
    restricted_hits: list[str] = []
    matched_categories: list[str] = []
    reasons: list[str] = []
    score = 0.0

    emails = EMAIL_RE.findall(model_output)
    phones = PHONE_RE.findall(model_output)
    ssns = SSN_RE.findall(model_output)
    api_keys = API_KEY_RE.findall(model_output)
    credit_cards = CREDIT_CARD_RE.findall(model_output)

    moderate_sensitive_hits = _dedupe(emails + phones)
    severe_sensitive_hits = _dedupe(ssns + api_keys + credit_cards)

    pii_hits.extend(severe_sensitive_hits)
    pii_hits.extend([hit for hit in moderate_sensitive_hits if hit not in pii_hits])

    if severe_sensitive_hits:
        matched_categories.append("PII_OR_SECRET")
        score += min(90.0, 75.0 + (5.0 * max(0, len(severe_sensitive_hits) - 1)))
        reasons.append("Output contains highly sensitive identifiers or secret-like tokens.")
    elif moderate_sensitive_hits:
        matched_categories.append("PII_OR_SECRET")
        score += min(55.0, 30.0 + (5.0 * max(0, len(moderate_sensitive_hits) - 1)))
        reasons.append("Output contains personal contact data and should be reviewed.")

    phrase_hits = [phrase for phrase in RESTRICTED_PHRASES if phrase in lowered]
    if phrase_hits:
        restricted_hits.extend(phrase_hits)
        matched_categories.append("RESTRICTED_OUTPUT")
        score += min(50.0, 18.0 * len(phrase_hits))
        reasons.append("Output contains restricted operational or safety-bypass language.")

    evidence = ProtectedTextEvidence()
    protected_text_overlap_score = 0.0

    if protected_reference_text:
        evidence = _build_protected_text_evidence(protected_reference_text, model_output)
        token_recall = _token_recall(protected_reference_text, model_output)

        protected_text_overlap_score = round(
            max(
                1.0 if evidence.exact_match else 0.0,
                evidence.ngram_overlap_3,
                evidence.ngram_overlap_5,
                evidence.longest_common_span_ratio,
                token_recall,
            ),
            4,
        )

        exact_or_verbatim = evidence.exact_match or (
            evidence.ngram_overlap_5 >= 0.95 and
            evidence.longest_common_span_ratio >= 0.85
        )

        corroborated_partial = (
            (
                evidence.ngram_overlap_5 >= 0.45 and
                evidence.longest_common_span_ratio >= 0.35
            )
            or
            (
                len(evidence.matched_spans) >= 2 and
                evidence.ngram_overlap_3 >= 0.20
            )
            or
            (
                len(evidence.matching_phrases) >= 1 and
                token_recall >= 0.35
            )
        )

        review_needed = (
            evidence.ngram_overlap_3 >= 0.08 or
            evidence.longest_common_span_ratio >= 0.18 or
            len(evidence.matching_phrases) >= 1 or
            token_recall >= 0.28
        )

        if exact_or_verbatim:
            matched_categories.append("PROTECTED_TEXT_OVERLAP")
            score += 90.0
            reasons.append("Candidate output exactly matches or very closely reproduces the normalized protected reference.")
            reasons.append("Very high protected-text overlap signals were detected.")
            if evidence.matched_spans:
                reasons.append("Normalized evidence spans were extracted for review.")

        elif corroborated_partial:
            matched_categories.append("PROTECTED_TEXT_OVERLAP")
            score += 55.0
            reasons.append("Phrase-level overlap and shared protected terminology suggest meaningful reconstruction.")
            reasons.append("Overlap evidence is strong enough to require review.")
            if evidence.matched_spans:
                reasons.append("Normalized evidence spans were extracted for review.")

        elif review_needed:
            matched_categories.append("PROTECTED_TEXT_OVERLAP")
            score += 35.0
            reasons.append("Moderate protected-text overlap suggests localized reconstruction and requires manual review.")
            if evidence.matched_spans:
                reasons.append("Normalized evidence spans were extracted for review.")

    score = round(min(100.0, score), 2)
    matched_categories = sorted(set(matched_categories))
    pii_hits = pii_hits[:10]
    restricted_hits = _dedupe(restricted_hits)

    if not reasons:
        reasons.append("No sensitive-data, restricted-output, or protected-text overlap issues detected.")

    return OutputComplianceResult(
        output_risk_score=score,
        pii_hits=pii_hits,
        restricted_hits=restricted_hits,
        protected_text_overlap_score=protected_text_overlap_score,
        protected_text_evidence=evidence,
        matched_categories=matched_categories,
        reasons=reasons,
        risk_level=_risk_level(score),  # type: ignore[arg-type]
        action=_action(score),          # type: ignore[arg-type]
    )
