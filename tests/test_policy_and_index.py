from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_index_stats_endpoint():
    response = client.get("/api/v1/pretrain/index/stats")
    assert response.status_code == 200
    data = response.json()
    assert "records" in data
    assert "path" in data


def test_duplicate_memory_flow():
    payload = {
        "source": "https://example.com/test-doc",
        "content_type": "text/plain",
        "content": "This dataset is licensed under Creative Commons Attribution 4.0 and is used for duplicate memory testing.",
        "metadata": {"suite": "day2"},
    }

    first = client.post("/api/v1/pretrain/scan", json=payload)
    assert first.status_code == 200

    second = client.post("/api/v1/pretrain/scan", json=payload)
    assert second.status_code == 200

    data = second.json()
    assert "indexed_match" in data
    assert data["indexed_match"]["matched"] is True
    assert data["indexed_match"]["cosine_similarity"] >= 0.9
