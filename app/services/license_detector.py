from urllib.parse import urlparse

from app.core.config import get_settings
from app.models.pretrain import LicenseDetectionResult, SourceAssessment


PUBLIC_DOMAIN_PATTERNS = [
    "public domain",
    "cc0",
    "creative commons zero",
]

CREATIVE_COMMONS_PATTERNS = [
    "creative commons",
    "cc-by",
    "cc by",
    "cc-by-sa",
    "attribution 4.0",
]

PROPRIETARY_PATTERNS = [
    "all rights reserved",
    "copyright",
    "unauthorized reproduction prohibited",
    "proprietary and confidential",
]


def _boost_confidence(base: float, provenance_confidence: float) -> float:
    return round(min(0.99, base + (0.05 * provenance_confidence)), 4)


def _secondary_resolve_from_metadata(metadata: dict, provenance_confidence: float):
    settings = get_settings()
    if not settings.secondary_license_resolver_enabled:
        return None

    hint_fields = [
        metadata.get("rights"),
        metadata.get("usage_rights"),
        metadata.get("terms"),
        metadata.get("copyright_notice"),
    ]
    hints = "\n".join(str(value) for value in hint_fields if value).lower()
    if not hints:
        return None

    evidence = ["Secondary license resolver used metadata rights fields"]

    for pattern in PUBLIC_DOMAIN_PATTERNS:
        if pattern in hints:
            evidence.append(f"Secondary resolver matched public-domain pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="PUBLIC_DOMAIN",
                confidence=_boost_confidence(0.82, provenance_confidence),
                evidence=evidence,
            )

    for pattern in CREATIVE_COMMONS_PATTERNS:
        if pattern in hints:
            evidence.append(f"Secondary resolver matched Creative Commons pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="CREATIVE_COMMONS",
                confidence=_boost_confidence(0.80, provenance_confidence),
                evidence=evidence,
            )

    for pattern in PROPRIETARY_PATTERNS:
        if pattern in hints:
            evidence.append(f"Secondary resolver matched proprietary pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="PROPRIETARY",
                confidence=_boost_confidence(0.78, provenance_confidence),
                evidence=evidence,
            )

    return None


def detect_license(
    source: str,
    normalized_text: str,
    metadata: dict,
    source_assessment: SourceAssessment,
    provenance_confidence: float,
) -> LicenseDetectionResult:
    lowered = normalized_text.lower()
    parsed = urlparse(source)
    domain = parsed.netloc.lower().replace("www.", "")

    evidence = []
    metadata_license = str(metadata.get("license", "")).strip()

    combined = lowered
    if metadata_license:
        combined = metadata_license.lower() + "\n" + combined
        evidence.append(f"Metadata license hint provided: '{metadata_license}'")

    if source_assessment.source_status == "ALLOWLISTED":
        if domain == "creativecommons.org":
            evidence.append("Allowlisted domain matched Creative Commons authority")
            return LicenseDetectionResult(
                detected_license="CREATIVE_COMMONS",
                confidence=_boost_confidence(0.95, provenance_confidence),
                evidence=evidence,
            )

        if domain == "data.gov":
            evidence.append("Allowlisted domain matched public-sector open data source")
            return LicenseDetectionResult(
                detected_license="PUBLIC_DOMAIN",
                confidence=_boost_confidence(0.95, provenance_confidence),
                evidence=evidence,
            )

        if domain == "wikipedia.org":
            evidence.append("Allowlisted domain matched known open-content encyclopedia")
            return LicenseDetectionResult(
                detected_license="CREATIVE_COMMONS",
                confidence=_boost_confidence(0.88, provenance_confidence),
                evidence=evidence,
            )

    for pattern in PUBLIC_DOMAIN_PATTERNS:
        if pattern in combined:
            evidence.append(f"Matched public-domain pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="PUBLIC_DOMAIN",
                confidence=_boost_confidence(0.92, provenance_confidence),
                evidence=evidence,
            )

    for pattern in CREATIVE_COMMONS_PATTERNS:
        if pattern in combined:
            evidence.append(f"Matched Creative Commons pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="CREATIVE_COMMONS",
                confidence=_boost_confidence(0.88, provenance_confidence),
                evidence=evidence,
            )

    for pattern in PROPRIETARY_PATTERNS:
        if pattern in combined:
            evidence.append(f"Matched proprietary pattern: '{pattern}'")
            return LicenseDetectionResult(
                detected_license="PROPRIETARY",
                confidence=_boost_confidence(0.85, provenance_confidence),
                evidence=evidence,
            )

    secondary = _secondary_resolve_from_metadata(
        metadata=metadata,
        provenance_confidence=provenance_confidence,
    )
    if secondary is not None:
        secondary.evidence = evidence + secondary.evidence
        return secondary

    if source_assessment.source_status == "BLOCKLISTED":
        evidence.append("Source domain is blocklisted; license confidence reduced")
        return LicenseDetectionResult(
            detected_license="UNKNOWN",
            confidence=0.20,
            evidence=evidence,
        )

    evidence.append("No definitive license markers found")
    return LicenseDetectionResult(
        detected_license="UNKNOWN",
        confidence=round(min(0.60, 0.30 + (0.20 * provenance_confidence)), 4),
        evidence=evidence,
    )
