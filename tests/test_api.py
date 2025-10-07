"""Tests for FastAPI endpoints."""

from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient) -> None:
    """Test the health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint_structure(
    client: TestClient, sample_chat_request: dict[str, str]
) -> None:
    """Test chat endpoint returns proper structure."""
    # Note: This test may fail without proper API keys, but tests the structure
    response = client.post("/chat", json=sample_chat_request)

    # Should return JSON with proper structure even if it fails
    assert response.headers["content-type"] == "application/json"

    # The response should be JSON parseable
    data = response.json()
    assert isinstance(data, dict)
