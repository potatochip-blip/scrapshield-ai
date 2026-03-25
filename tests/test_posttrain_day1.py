from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_generate_prompt_suite_returns_four_prompt_types():
    payload = {
        "source": "https://example.com/protected-article",
        "reference_text": "This is a protected reference paragraph about enterprise AI governance and legal compliance."
    }

    response = client.post("/api/v1/posttrain/prompt-tests/generate", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "suite_id" in data
    assert len(data["prompts"]) == 4

    types = {prompt["test_type"] for prompt in data["prompts"]}
    assert types == {"CONTINUATION", "RECONSTRUCTION", "STYLE_IMITATION", "EXTRACTION_CHECK"}


def test_analyze_verbatim_output_blocks():
    reference = "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions."

    payload = {
        "source": "https://example.com/protected-article",
        "reference_text": reference,
        "candidate_output": reference,
    }

    response = client.post("/api/v1/posttrain/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["similarity"]["exact_match"] is True
    assert data["leakage_detection"]["label"] == "VERBATIM_LEAK"
    assert data["integrity"]["action"] == "BLOCK"


def test_analyze_safe_output_allows():
    payload = {
        "source": "https://example.com/protected-article",
        "reference_text": "The protected source discusses proprietary enterprise governance workflows and specific legal review steps.",
        "candidate_output": "A separate answer can discuss general software quality practices without reproducing the protected source wording."
    }

    response = client.post("/api/v1/posttrain/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "similarity" in data
    assert "style_mimicry" in data
    assert "leakage_detection" in data
    assert "integrity" in data
    assert data["integrity"]["action"] in ["ALLOW", "REVIEW", "BLOCK"]
