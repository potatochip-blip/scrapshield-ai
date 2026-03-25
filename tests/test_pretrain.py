from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_pretrain_scan():
    payload = {
        "source": "https://creativecommons.org/licenses/by/4.0/",
        "content_type": "text/plain",
        "content": "This work is licensed under Creative Commons Attribution 4.0 International.",
        "metadata": {"owner": "Creative Commons"},
    }

    response = client.post("/api/v1/pretrain/scan", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "passport" in data
    assert "fingerprint" in data
    assert "license_detection" in data
    assert data["passport"]["license"] in [
        "PUBLIC_DOMAIN",
        "CREATIVE_COMMONS",
        "PROPRIETARY",
        "UNKNOWN",
    ]
    assert 0 <= data["passport"]["trust_score"] <= 100
