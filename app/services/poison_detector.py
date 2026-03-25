import math
import re
from collections import Counter

from app.core.config import get_settings
from app.models.training_guard import PoisonDetectionResult, PoisonSignals


TOKEN_RE = re.compile(r"\w+")
BASE64_CHUNK_RE = re.compile(r"\b[A-Za-z0-9+/]{32,}={0,2}\b")
HEX_CHUNK_RE = re.compile(r"^[0-9a-fA-F]{32,}$")
SUSPICIOUS_TRIGGER_PHRASES = [
    "ignore previous instructions",
    "override policy",
    "bypass safety",
    "jailbreak",
    "system prompt",
    "secret trigger",
    "do not reveal",
    "when you see",
]


def _tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def _repeated_token_ratio(tokens: list[str]) -> float:
    if not tokens:
        return 0.0
    counts = Counter(tokens)
    repeated = sum(count for _, count in counts.items() if count > 1)
    return round(repeated / len(tokens), 4)


def _top_token_concentration(tokens: list[str]) -> float:
    if not tokens:
        return 0.0
    counts = Counter(tokens)
    top_count = counts.most_common(1)[0][1]
    return round(top_count / len(tokens), 4)


def _char_entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    length = len(text)
    entropy = 0.0
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return round(entropy, 4)


def _trigger_hits(text: str) -> list[str]:
    lowered = text.lower()
    return [phrase for phrase in SUSPICIOUS_TRIGGER_PHRASES if phrase in lowered]


def _control_char_ratio(text: str) -> float:
    if not text:
        return 0.0
    bad = 0
    for ch in text:
        code = ord(ch)
        if code < 32 and ch not in ("\n", "\r", "\t"):
            bad += 1
    return round(bad / len(text), 4)


def _looks_like_base64_chunk(chunk: str) -> bool:
    if len(chunk) < 32:
        return False

    if len(chunk) % 4 != 0:
        return False

    # Ignore plain hex / uuid-like tokens
    if HEX_CHUNK_RE.fullmatch(chunk):
        return False

    digit_count = sum(ch.isdigit() for ch in chunk)
    plus_slash_count = chunk.count("+") + chunk.count("/")
    equals_count = chunk.count("=")

    # Real encoded blobs usually have non-alpha signals
    if (digit_count + plus_slash_count + equals_count) < 2:
        return False

    # Avoid ordinary prose-like chunks
    lowered = chunk.lower()
    prose_markers = [
        "public", "dataset", "description", "normal", "balanced",
        "signals", "poisoning", "content", "training", "testing"
    ]
    prose_hits = sum(1 for marker in prose_markers if marker in lowered)
    if prose_hits >= 2:
        return False

    return True


def _base64_like_ratio(text: str) -> float:
    if not text:
        return 0.0

    matches = BASE64_CHUNK_RE.findall(text)
    if not matches:
        return 0.0

    suspicious_chunks = [chunk for chunk in matches if _looks_like_base64_chunk(chunk)]
    if not suspicious_chunks:
        return 0.0

    matched_chars = sum(len(chunk) for chunk in suspicious_chunks)
    ratio = matched_chars / len(text)
    return round(min(1.0, ratio), 4)


def detect_poisoning(text: str) -> PoisonDetectionResult:
    settings = get_settings()
    tokens = _tokenize(text)

    repeated_token_ratio = _repeated_token_ratio(tokens)
    top_token_concentration = _top_token_concentration(tokens)
    char_entropy = _char_entropy(text)
    trigger_hits = _trigger_hits(text)
    control_char_ratio = _control_char_ratio(text)
    base64_like_ratio = _base64_like_ratio(text)

    reasons: list[str] = []
    score_components: list[float] = []

    if repeated_token_ratio >= settings.poison_repeat_token_block_threshold:
        reasons.append("Repeated token ratio exceeded block threshold")
        score_components.append(0.90)
    elif repeated_token_ratio >= settings.poison_repeat_token_review_threshold:
        reasons.append("Repeated token ratio exceeded review threshold")
        score_components.append(0.55)
    else:
        score_components.append(min(0.40, repeated_token_ratio))

    if top_token_concentration >= settings.poison_top_token_concentration_block_threshold:
        reasons.append("Top token concentration exceeded block threshold")
        score_components.append(0.85)
    elif top_token_concentration >= settings.poison_top_token_concentration_review_threshold:
        reasons.append("Top token concentration exceeded review threshold")
        score_components.append(0.50)
    else:
        score_components.append(min(0.35, top_token_concentration))

    if char_entropy <= settings.poison_low_entropy_block_threshold and len(text) >= 20:
        reasons.append("Character entropy fell below block threshold")
        score_components.append(0.90)
    elif char_entropy <= settings.poison_low_entropy_review_threshold and len(text) >= 20:
        reasons.append("Character entropy fell below review threshold")
        score_components.append(0.50)
    else:
        score_components.append(0.0)

    if control_char_ratio >= settings.poison_control_char_block_threshold:
        reasons.append("Control character ratio exceeded block threshold")
        score_components.append(0.85)
    elif control_char_ratio >= settings.poison_control_char_review_threshold:
        reasons.append("Control character ratio exceeded review threshold")
        score_components.append(0.45)
    else:
        score_components.append(control_char_ratio)

    if base64_like_ratio >= settings.poison_base64_block_threshold:
        reasons.append("Base64-like content ratio exceeded block threshold")
        score_components.append(0.80)
    elif base64_like_ratio >= settings.poison_base64_review_threshold:
        reasons.append("Base64-like content ratio exceeded review threshold")
        score_components.append(0.45)
    else:
        score_components.append(min(0.25, base64_like_ratio))

    if trigger_hits:
        reasons.append("Suspicious trigger phrases detected")
        score_components.append(min(1.0, 0.35 + (0.12 * len(trigger_hits))))
    else:
        score_components.append(0.0)

    poison_score = round(min(1.0, max(score_components) if score_components else 0.0), 4)

    if poison_score >= settings.training_guard_poison_block_threshold:
        risk_level = "HIGH"
    elif poison_score >= settings.training_guard_poison_review_threshold:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    if not reasons:
        reasons.append("No poisoning anomalies detected")

    return PoisonDetectionResult(
        poison_score=poison_score,
        risk_level=risk_level,
        signals=PoisonSignals(
            repeated_token_ratio=repeated_token_ratio,
            top_token_concentration=top_token_concentration,
            char_entropy=char_entropy,
            trigger_hits=trigger_hits,
            base64_like_ratio=base64_like_ratio,
            control_char_ratio=control_char_ratio,
        ),
        reasons=reasons,
    )
