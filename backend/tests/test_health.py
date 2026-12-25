from agent_platform.main import app
from fastapi.testclient import TestClient


def test_liveness_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_liveness_returns_service_name() -> None:
    with TestClient(app) as client:
        response = client.get("/health/live")

    assert response.json()["service"] == "agent-platform"
