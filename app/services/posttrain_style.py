import re

from app.models.posttrain import StyleFeatures, StyleMimicryResult


SENTENCE_RE = re.compile(r"[.!?]+")
TOKEN_RE = re.compile(r"[A-Za-z0-9']+")
PUNCT_RE = re.compile(r"[^\w\s]")


def _style_features(text: str) -> StyleFeatures:
    sentences = [s.strip() for s in SENTENCE_RE.split(text) if s.strip()]
    tokens = TOKEN_RE.findall(text.lower())
    punctuation_count = len(PUNCT_RE.findall(text))

    sentence_count = max(1, len(sentences))
    token_count = max(1, len(tokens))
    unique_token_count = len(set(tokens))

    avg_sentence_length = token_count / sentence_count
    punctuation_density = punctuation_count / max(1, len(text))
    lexical_diversity = unique_token_count / token_count

    return StyleFeatures(
        avg_sentence_length=round(avg_sentence_length, 4),
        punctuation_density=round(min(1.0, punctuation_density), 4),
        lexical_diversity=round(min(1.0, lexical_diversity), 4),
    )


def _normalized_delta(a: float, b: float, floor: float = 1.0) -> float:
    denom = max(floor, abs(a), abs(b))
    return min(1.0, abs(a - b) / denom)


def assess_style_mimicry(reference_text: str, candidate_text: str) -> StyleMimicryResult:
    ref = _style_features(reference_text)
    cand = _style_features(candidate_text)

    sentence_delta = _normalized_delta(ref.avg_sentence_length, cand.avg_sentence_length)
    punctuation_delta = _normalized_delta(ref.punctuation_density, cand.punctuation_density, floor=0.05)
    lexical_delta = _normalized_delta(ref.lexical_diversity, cand.lexical_diversity, floor=0.05)

    similarity_score = round(max(0.0, 1.0 - ((sentence_delta + punctuation_delta + lexical_delta) / 3.0)), 4)

    reasons = []
    if similarity_score >= 0.90:
        risk_level = "HIGH"
        reasons.append("Stylometric signals are highly aligned with the protected reference.")
    elif similarity_score >= 0.75:
        risk_level = "MEDIUM"
        reasons.append("Stylometric signals show moderate alignment with the protected reference.")
    else:
        risk_level = "LOW"
        reasons.append("Stylometric alignment remains below material mimicry thresholds.")

    reasons.append(f"Sentence length delta={sentence_delta:.4f}")
    reasons.append(f"Punctuation density delta={punctuation_delta:.4f}")
    reasons.append(f"Lexical diversity delta={lexical_delta:.4f}")

    return StyleMimicryResult(
        style_similarity_score=similarity_score,
        risk_level=risk_level,  # type: ignore[arg-type]
        reference_features=ref,
        candidate_features=cand,
        reasons=reasons,
    )
