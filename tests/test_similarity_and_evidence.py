from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_similarity_signals_and_evidence_items():
    token = uuid4().hex

    payload = {
        "source": f"https://example.com/duplicate-test/{token}",
        "content_type": "text/plain",
        "content": f"This Creative Commons dataset {token} is used for similarity signal and evidence generation testing.",
        "metadata": {
            "owner": "Example Org",
            "collection": "day4-duplicate-suite",
            "license": "Creative Commons Attribution 4.0"
        },
    }

    first = client.post("/api/v1/pretrain/scan", json=payload)
    assert first.status_code == 200

    second = client.post("/api/v1/pretrain/scan", json=payload)
    assert second.status_code == 200

    data = second.json()
    assert data["indexed_match"]["matched"] is True
    assert data["similarity"]["signals"]["combined_similarity"] >= 0.90
    assert data["similarity"]["signals"]["jaccard_similarity"] >= 0.90
    assert len(data["passport"]["evidence_items"]) > 0
    assert data["passport"]["similarity_signals"]["combined_similarity"] == data["similarity"]["signals"]["combined_similarity"]


def test_secondary_license_resolver_from_metadata():
    token = uuid4().hex

    payload = {
        "source": f"https://github.com/example/repo/{token}",
        "content_type": "text/plain",
        "content": f"Repository notes {token} for secondary license resolver testing.",
        "metadata": {
            "owner": "Example Lab",
            "collection": "day4-license-suite",
            "usage_rights": "CC BY 4.0"
        },
    }

    response = client.post("/api/v1/pretrain/scan", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["license_detection"]["detected_license"] == "CREATIVE_COMMONS"
    assert len(data["passport"]["evidence_summary"]) > 0
