from uuid import uuid4

from app.models.pretrain import DatasetScanRequest
from app.services.passport_service import build_passport_response
from app.services.poison_detector import detect_poisoning
from app.services.gatekeeper import evaluate_gatekeeper

token = uuid4().hex

request = DatasetScanRequest(
    source=f"https://data.gov/dataset/{token}",
    content_type="text/plain",
    content=f"Public domain dataset {token} for training guard allow testing.",
    metadata={
        "owner": "US Government",
        "collection": "week2-day1-allow",
        "license": "public domain",
        "acquired_at": "2026-03-20",
    },
)

pretrain_result = build_passport_response(request)
poison_result = detect_poisoning(request.content)
gatekeeper_result = evaluate_gatekeeper(pretrain_result, poison_result)

print("PASSPORT DECISION:", pretrain_result.passport.decision)
print("SOURCE STATUS:", pretrain_result.passport.source_status)
print("LICENSE:", pretrain_result.passport.license)
print("TRUST SCORE:", pretrain_result.passport.trust_score)
print("PROVENANCE CONFIDENCE:", pretrain_result.passport.provenance_confidence)
print("DUPLICATE RISK:", pretrain_result.passport.duplicate_risk_score)
print("POISON SCORE:", poison_result.poison_score)
print("GATEKEEPER DECISION:", gatekeeper_result.decision)
print("GATEKEEPER REASONS:", gatekeeper_result.reasons)
