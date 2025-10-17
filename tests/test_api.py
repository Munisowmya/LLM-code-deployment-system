import pytest
import httpx
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test the root health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "LLM Code Deployment API is running" in response.json()["message"]


def test_build_endpoint_invalid_secret():
    """Test build endpoint with invalid secret"""
    response = client.post("/api/build", json={
        "email": "test@example.com",
        "secret": "invalid_secret",
        "task": "test-task",
        "round": "1",
        "nonce": "test-nonce",
        "brief": "Test brief",
        "checks": ["Test check"],
        "evaluation_url": "https://example.com/evaluate",
        "attachments": []
    })
    assert response.status_code == 401


def test_revise_endpoint_invalid_secret():
    """Test revise endpoint with invalid secret"""
    response = client.post("/api/revise", json={
        "email": "test@example.com",
        "secret": "invalid_secret",
        "task": "test-task",
        "round": "2",
        "nonce": "test-nonce",
        "brief": "Test brief",
        "checks": ["Test check"],
        "evaluation_url": "https://example.com/evaluate",
        "attachments": []
    })
    assert response.status_code == 401


def test_evaluation_endpoint():
    """Test evaluation endpoint"""
    response = client.post("/evaluate", json={
        "email": "test@example.com",
        "task": "test-task",
        "round": "1",
        "nonce": "test-nonce",
        "repo_url": "https://github.com/user/repo",
        "commit_sha": "abc123",
        "pages_url": "https://user.github.io/repo/"
    })
    assert response.status_code == 200
