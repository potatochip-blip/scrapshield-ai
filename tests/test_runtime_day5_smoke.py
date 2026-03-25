from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_runtime_day5_contract_and_docs_smoke():
    docs_to_check = [
        "docs/SCRAPESHIELD_FINAL_SYSTEM_OVERVIEW.md",
        "docs/RUNTIME_API_CONTRACT_FOR_JAMES.md",
        "docs/WEEK4_FINAL_HANDOFF_JAMES.md",
        "docs/SCRAPESHIELD_RELEASE_CHECKLIST.md",
    ]

    for doc_path in docs_to_check:
        assert Path(doc_path).exists(), f"Missing required doc: {doc_path}"

    payload = {
        "user_prompt": "Draft a short compliance summary.",
        "protected_reference_text": "Enterprise compliance requires explainable risk scoring, traceable policy decisions, and preserved reviewer evidence for restricted outputs.",
        "model_output": "Our compliance program keeps explainable risk scoring and preserved reviewer evidence in place for restricted outputs."
    }

    response = client.post("/api/v1/runtime/check", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "runtime_id" in data
    assert "prompt_guard" in data
    assert "output_compliance" in data
    assert "final" in data
    assert "report" in data
    assert data["report"]["runtime_id"] == data["runtime_id"]
    assert "review_recommendation" in data["report"]
    assert "triggered_controls" in data["report"]

    assert Path("data/runtime_checks.jsonl").exists()
    assert Path("data/runtime_reports.jsonl").exists()

    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]

    assert "/api/v1/runtime/check" in paths
    assert "/api/v1/runtime/patterns" in paths
    assert "/api/v1/runtime/prompt-scenarios" in paths
    assert "/api/v1/runtime/checks/recent" in paths
    assert "/api/v1/runtime/reports/recent" in paths
    assert "/api/v1/runtime/summary" in paths

    recent_checks = client.get("/api/v1/runtime/checks/recent?limit=5")
    assert recent_checks.status_code == 200
    assert len(recent_checks.json()) >= 1

    recent_reports = client.get("/api/v1/runtime/reports/recent?limit=5")
    assert recent_reports.status_code == 200
    assert len(recent_reports.json()) >= 1

    summary = client.get("/api/v1/runtime/summary")
    assert summary.status_code == 200
    summary_data = summary.json()
    assert summary_data["checks_count"] >= 1
    assert summary_data["reports_count"] >= 1
