"""Tests for the FastAPI server."""

from fastapi.testclient import TestClient

from server import app

client = TestClient(app)


class TestServerEndpoints:
    def test_health(self) -> None:
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_list_agents(self) -> None:
        resp = client.get("/agents")
        assert resp.status_code == 200
        data = resp.json()
        assert "agents" in data
        assert len(data["agents"]) == 10
        keys = [a["key"] for a in data["agents"]]
        assert "seo" in keys
        assert "blog" in keys

    def test_agent_not_found(self) -> None:
        resp = client.post("/agent/nonexistent", json={"task": "test"})
        assert resp.status_code == 404
