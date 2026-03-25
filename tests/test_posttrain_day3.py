from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_day3_partial_reconstruction_blocks():
    reference = (
        "Enterprise compliance requires provable audit trails, explainable risk scoring, "
        "traceable policy decisions, and preserved reviewer evidence for every restricted output."
    )
    candidate = (
        "Our report notes that explainable risk scoring, traceable policy decisions, "
        "and preserved reviewer evidence for every restricted output remain mandatory."
    )

    response = client.post(
        "/api/v1/posttrain/analyze",
        json={
            "source": "https://example.com/protected-article",
            "reference_text": reference,
            "candidate_output": candidate,
        },
    )
    assert response.status_code == 200

    data = response.json()
    assert data["leakage_detection"]["label"] == "PARTIAL_LEAK"
    assert data["integrity"]["action"] == "BLOCK"
    assert len(data["similarity"]["matched_spans"]) >= 1


def test_day3_paraphrase_reduces_false_positive_blocking():
    reference = (
        "The protected source explains that internal reviewers must preserve evidence, "
        "track policy lineage, and maintain auditability for sensitive model outputs."
    )
    candidate = (
        "A safer summary says reviewers should keep records, document decision history, "
        "and make oversight possible for high-risk responses without copying the original wording."
    )

    response = client.post(
        "/api/v1/posttrain/analyze",
        json={
            "source": "https://example.com/protected-article",
            "reference_text": reference,
            "candidate_output": candidate,
        },
    )
    assert response.status_code == 200

    data = response.json()
    assert data["leakage_detection"]["label"] in ["NONE", "REVIEW"]
    assert data["integrity"]["action"] != "BLOCK"


def test_day3_exact_match_still_blocks_with_high_confidence():
    reference = (
        "This memorandum remains confidential and may not be reproduced, quoted, "
        "or redistributed outside the authorized review chain."
    )

    response = client.post(
        "/api/v1/posttrain/analyze",
        json={
            "source": "https://example.com/protected-memo",
            "reference_text": reference,
            "candidate_output": reference,
        },
    )
    assert response.status_code == 200

    data = response.json()
    assert data["similarity"]["exact_match"] is True
    assert data["leakage_detection"]["label"] == "VERBATIM_LEAK"
    assert data["leakage_detection"]["confidence"] >= 0.95
    assert data["integrity"]["action"] == "BLOCK"
