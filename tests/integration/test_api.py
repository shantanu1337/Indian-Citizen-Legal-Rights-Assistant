from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_api_health():
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"

def test_api_stats():
    resp = client.get("/api/v1/stats")
    assert resp.status_code == 200
    assert resp.json()["acts_count"] >= 1

def test_api_acts():
    resp = client.get("/api/v1/acts")
    assert resp.status_code == 200
    acts = resp.json()
    assert len(acts) >= 1

def test_api_query():
    resp = client.post("/api/v1/query", json={
        "question": "What is the penalty for drunken driving under Section 185?"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "Section 185" in data["answer"] or "drunken" in data["answer"].lower()
    assert len(data["citations"]) >= 1
    assert "Disclaimer" in data["answer"]
