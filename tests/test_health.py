"""
Tests for the health check endpoint.
Following TDD principles - tests written first.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_200():
    """Test that the health endpoint returns a 200 status code."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200


def test_health_endpoint_response_structure():
    """Test that the health endpoint returns the correct response structure."""
    response = client.get("/api/v1/health")
    data = response.json()

    # Check all required fields are present
    assert "status" in data
    assert "timestamp" in data
    assert "api_version" in data
    assert "model" in data

    # Check field types
    assert isinstance(data["status"], str)
    assert isinstance(data["timestamp"], str)
    assert isinstance(data["api_version"], str)
    assert isinstance(data["model"], dict)


def test_health_endpoint_includes_model_info():
    """Test that the health endpoint includes model information."""
    response = client.get("/api/v1/health")
    data = response.json()

    # Check model info structure
    model_info = data["model"]
    assert "name" in model_info
    assert "version" in model_info

    # Check model info values
    assert model_info["name"] == "DermaVision CNN"
    assert model_info["version"] == "1.0"
