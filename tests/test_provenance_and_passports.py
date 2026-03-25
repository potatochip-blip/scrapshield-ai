from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_provenance_and_recent_passports():
    token = uuid4().hex

    payload = {
        "source": f"https://data.gov/dataset/{token}",
        "content_type": "text/plain",
        "content": f"Public domain dataset {token} for provenance confidence validation.",
        "metadata": {
            "owner": "US Government",
            "collection": "day3-suite",
            "license": "public domain",
            "acquired_at": "2026-03-20"
        },
    }

    response = client.post("/api/v1/pretrain/scan", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["source_assessment"]["source_status"] == "ALLOWLISTED"
    assert data["provenance"]["provenance_confidence"] >= 0.60
    assert data["passport"]["verified"] is True

    stats = client.get("/api/v1/pretrain/passports/stats")
    assert stats.status_code == 200
    assert "records" in stats.json()

    recent = client.get("/api/v1/pretrain/passports/recent?limit=5")
    assert recent.status_code == 200
    items = recent.json()
    assert isinstance(items, list)
    assert any(item["passport_id"] == data["passport"]["passport_id"] for item in items)


def test_blocklisted_domain_is_blocked():
    token = uuid4().hex

    payload = {
        "source": f"https://pirated-books.example/{token}",
        "content_type": "text/plain",
        "content": f"Leaked proprietary manuscript archive {token}",
        "metadata": {
            "collection": "risk-suite"
        },
    }

    response = client.post("/api/v1/pretrain/scan", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["source_assessment"]["source_status"] == "BLOCKLISTED"
    assert data["policy"]["decision"] == "BLOCK"
    assert data["passport"]["decision"] == "BLOCK"
