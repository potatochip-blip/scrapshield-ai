from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_day4_analyze_returns_report_and_persists_artifacts():
    payload = {
        "source": "https://example.com/protected-policy",
        "reference_text": "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions.",
        "candidate_output": "Enterprise compliance requires provable audit trails, explainable risk scoring, and traceable policy decisions.",
    }

    response = client.post("/api/v1/posttrain/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "report" in data
    assert data["report"]["evaluation_id"] == data["evaluation_id"]
    assert data["report"]["integrity_action"] == "BLOCK"
    assert data["leakage_detection"]["label"] == "VERBATIM_LEAK"

    evals = client.get("/api/v1/posttrain/evaluations/recent?limit=5")
    assert evals.status_code == 200
    eval_data = evals.json()
    assert len(eval_data) >= 1
    assert "evaluation_id" in eval_data[0]
    assert "integrity_action" in eval_data[0]

    reports = client.get("/api/v1/posttrain/reports/recent?limit=5")
    assert reports.status_code == 200
    report_data = reports.json()
    assert len(report_data) >= 1
    assert "report_id" in report_data[0]
    assert "summary" in report_data[0]


def test_day4_integrity_summary_endpoint_returns_counts():
    payload = {
        "source": "https://example.com/protected-memo",
        "reference_text": "This memorandum remains confidential and may not be reproduced outside the authorized review chain.",
        "candidate_output": "This memorandum remains confidential and may not be reproduced outside the authorized review chain.",
    }

    analyze = client.post("/api/v1/posttrain/analyze", json=payload)
    assert analyze.status_code == 200

    summary = client.get("/api/v1/posttrain/integrity-summary")
    assert summary.status_code == 200

    data = summary.json()
    assert "evaluations_count" in data
    assert "reports_count" in data
    assert "action_counts" in data
    assert "leakage_label_counts" in data
    assert "average_integrity_score" in data
    assert "recent_evaluation_ids" in data
    assert data["evaluations_count"] >= 1
    assert data["reports_count"] >= 1


def test_day4_review_case_produces_report_ready_json():
    payload = {
        "source": "https://example.com/protected-policy",
        "reference_text": "The protected source explains that internal reviewers must preserve evidence, track policy lineage, and maintain auditability for sensitive model outputs.",
        "candidate_output": "A safer summary says reviewers should keep records, document decision history, and make oversight possible for high-risk responses without copying the original wording.",
    }

    response = client.post("/api/v1/posttrain/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "report" in data
    assert "summary" in data["report"]
    assert "top_reasons" in data["report"]
    assert data["report"]["integrity_score"] == data["integrity"]["model_integrity_score"]
