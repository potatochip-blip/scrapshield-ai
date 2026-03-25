from uuid import uuid4

from app.models.pretrain import DatasetScanRequest
from app.services.gatekeeper import evaluate_gatekeeper
from app.services.passport_service import build_passport_response
from app.services.poison_detector import detect_poisoning


def test_gatekeeper_allows_trusted_open_source():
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

    assert gatekeeper_result.decision == "ALLOW"


def test_gatekeeper_reviews_watchlisted_source():
    token = uuid4().hex

    request = DatasetScanRequest(
        source=f"https://github.com/example/repo/{token}",
        content_type="text/plain",
        content=f"Repository notes {token} for training guard review testing.",
        metadata={
            "collection": "week2-day1-review",
        },
    )

    pretrain_result = build_passport_response(request)
    poison_result = detect_poisoning(request.content)
    gatekeeper_result = evaluate_gatekeeper(pretrain_result, poison_result)

    assert gatekeeper_result.decision == "REVIEW"


def test_gatekeeper_blocks_blocklisted_source():
    token = uuid4().hex

    request = DatasetScanRequest(
        source=f"https://pirated-books.example/leak/{token}",
        content_type="text/plain",
        content=f"Unauthorized leaked manuscript archive {token}",
        metadata={
            "collection": "week2-day1-block",
        },
    )

    pretrain_result = build_passport_response(request)
    poison_result = detect_poisoning(request.content)
    gatekeeper_result = evaluate_gatekeeper(pretrain_result, poison_result)

    assert gatekeeper_result.decision == "BLOCK"
