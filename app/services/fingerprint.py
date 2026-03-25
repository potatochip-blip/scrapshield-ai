import hashlib

from app.models.pretrain import FingerprintResult


def sha256_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fingerprint_text(original_text: str, normalized_text: str) -> FingerprintResult:
    return FingerprintResult(
        sha256=sha256_hash(normalized_text),
        content_length=len(original_text),
        normalized_length=len(normalized_text),
    )
