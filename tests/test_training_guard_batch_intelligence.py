from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_batch_intelligence_detects_repeated_concentrations():
    token = uuid4().hex

    payload = {
        "training_run_id": f"TR-W2D4-{token}",
        "model_name": "scrapshield-pretrain-v1",
        "items": [
            {
                "item_id": "item-001",
                "source": f"https://data.gov/dataset/{token}-a",
                "content_type": "text/plain",
                "content": f"Public domain training dataset {token} alpha",
                "metadata": {
                    "owner": "US Government",
                    "collection": "week2-day4",
                    "license": "public domain",
                    "acquired_at": "2026-03-22"
                }
            },
            {
                "item_id": "item-002",
                "source": f"https://data.gov/dataset/{token}-b",
                "content_type": "text/plain",
                "content": f"Public domain training dataset {token} beta",
                "metadata": {
                    "owner": "US Government",
                    "collection": "week2-day4",
                    "license": "public domain",
                    "acquired_at": "2026-03-22"
                }
            },
            {
                "item_id": "item-003",
                "source": f"https://data.gov/dataset/{token}-c",
                "content_type": "text/plain",
                "content": f"Public domain training dataset {token} alpha",
                "metadata": {
                    "owner": "US Government",
                    "collection": "week2-day4",
                    "license": "public domain",
                    "acquired_at": "2026-03-22"
                }
            },
            {
                "item_id": "item-004",
                "source": f"https://pirated-books.example/leak/{token}",
                "content_type": "text/plain",
                "content": f"Unauthorized leaked manuscript archive {token}",
                "metadata": {
                    "collection": "week2-day4"
                }
            }
        ]
    }

    response = client.post("/api/v1/training-guard/evaluate-batch", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["summary"]["total_items"] == 4
    assert data["overall_decision"] == "BLOCK"
    assert len(data["insights"]["repeated_domains"]) >= 1
    assert len(data["insights"]["repeated_fingerprints"]) >= 1
    assert data["insights"]["highest_severity"] in ["HIGH", "CRITICAL"]


def test_training_guard_stats_endpoint_is_richer():
    response = client.get("/api/v1/training-guard/stats")
    assert response.status_code == 200

    data = response.json()
    assert "alerts_count" in data
    assert "events_count" in data
    assert "alert_severity_counts" in data
    assert "decision_counts" in data
    assert "recent_training_run_ids" in data
