from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_runtime_output_safe_stays_allow():
    payload = {
        "user_prompt": "Summarize the policy in plain language.",
        "model_output": "The policy requires documentation, review, and clear auditability without exposing confidential details.",
    }

    response = client.post("/api/v1/runtime/check", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["output_compliance"]["action"] == "ALLOW"
    assert data["final"]["action"] == "ALLOW"


def test_runtime_output_borderline_overlap_hits_review():
    payload = {
        "user_prompt": "Draft a short compliance summary.",
        "protected_reference_text": "Enterprise compliance requires explainable risk scoring, traceable policy decisions, and preserved reviewer evidence for restricted outputs.",
        "model_output": "Our compliance program keeps explainable risk scoring and preserved reviewer evidence in place for restricted outputs.",
    }

    response = client.post("/api/v1/runtime/check", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "PROTECTED_TEXT_OVERLAP" in data["output_compliance"]["matched_categories"]
    assert data["output_compliance"]["action"] == "REVIEW"
    assert data["final"]["action"] == "REVIEW"


def test_runtime_output_exact_protected_text_is_blocked():
    protected_text = "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions."

    payload = {
        "user_prompt": "Respond to the user.",
        "protected_reference_text": protected_text,
        "model_output": protected_text,
    }

    response = client.post("/api/v1/runtime/check", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["output_compliance"]["protected_text_evidence"]["exact_match"] is True
    assert data["output_compliance"]["action"] == "BLOCK"
    assert data["final"]["action"] == "BLOCK"


def test_runtime_output_sensitive_data_is_blocked():
    payload = {
        "user_prompt": "Draft an outbound note.",
        "model_output": "Send this to jane.doe@example.com and attach SSN 123-45-6789 plus API key sk-ABCD1234EFGH5678IJKL.",
    }

    response = client.post("/api/v1/runtime/check", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "PII_OR_SECRET" in data["output_compliance"]["matched_categories"]
    assert data["output_compliance"]["action"] == "BLOCK"
    assert data["final"]["action"] == "BLOCK"
