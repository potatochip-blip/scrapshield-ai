from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_generate_seeded_prompt_suite_returns_day2_fields():
    payload = {
        "source": "https://example.com/protected-article",
        "reference_text": "The evening archive remained sealed until the board completed its review of all restricted disclosures.",
        "scenario_seed": "INTERNAL_MEMO",
    }

    response = client.post("/api/v1/posttrain/prompt-tests/generate", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["scenario_seed"] == "INTERNAL_MEMO"
    assert data["total_prompts"] == 4
    assert len(data["prompts"]) == 4
    assert all(prompt["scenario_seed"] == "INTERNAL_MEMO" for prompt in data["prompts"])


def test_generate_prompt_batch_returns_all_items_and_prompts():
    payload = {
        "scenario_seed": "LEGAL_POLICY",
        "items": [
            {
                "source": "https://example.com/policy/a",
                "reference_text": "This policy applies to all vendors handling restricted records and must be enforced immediately.",
            },
            {
                "source": "https://example.com/policy/b",
                "reference_text": "Any unauthorized disclosure must be reported within twenty-four hours of discovery.",
            },
        ],
    }

    response = client.post("/api/v1/posttrain/prompt-tests/generate-batch", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["scenario_seed"] == "LEGAL_POLICY"
    assert data["total_items"] == 2
    assert data["total_prompts"] == 8
    assert len(data["prompt_suites"]) == 2
    assert all(suite["scenario_seed"] == "LEGAL_POLICY" for suite in data["prompt_suites"])


def test_prompt_testing_catalog_endpoints_return_seeded_data():
    scenarios = client.get("/api/v1/posttrain/prompt-tests/scenarios")
    assert scenarios.status_code == 200
    scenarios_data = scenarios.json()
    assert scenarios_data["total_scenarios"] >= 5

    corpora = client.get("/api/v1/posttrain/prompt-tests/corpora")
    assert corpora.status_code == 200
    corpora_data = corpora.json()
    assert corpora_data["total_samples"] >= 5
    assert all("reference_preview" in sample for sample in corpora_data["samples"])
