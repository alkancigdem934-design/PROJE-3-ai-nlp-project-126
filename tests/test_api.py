from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_positive_analysis():
    response = client.post("/analyze", json={"text": "Bu harika bir ürün, çok memnun kaldım!"})
    assert response.status_code == 200
    body = response.json()
    assert body["label"] == "Olumlu"
    assert body["word_count"] > 0
    assert body["sentence_count"] == 1
    assert 0.0 <= body["score"] <= 1.0


def test_negative_analysis():
    response = client.post("/analyze", json={"text": "Bu deneyim kötü ve berbat oldu."})
    assert response.status_code == 200
    assert response.json()["label"] == "Olumsuz"


def test_neutral_analysis():
    response = client.post("/analyze", json={"text": "Bugün hava bulutlu."})
    assert response.status_code == 200
    assert response.json()["label"] == "Nötr"


def test_blank_analysis():
    response = client.post("/analyze", json={"text": "   "})
    assert response.status_code == 422
