"""Pytest configuration and fixtures"""

import pytest
from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client():
    """Фикстура TestClient для FastAPI"""
    return TestClient(app)

