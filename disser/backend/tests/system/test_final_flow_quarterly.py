"""
Системный тест: моделирование полного сценария расчета.
"""

import pytest
from fastapi.testclient import TestClient

from backend.main import app


def _sample_project_payload():
    return {
        "name": "Test Project",
        "site_area_ha": 10.0,
        "far": 2.2,
        "structure": {"res": 0.6, "com": 0.3, "soc": 0.1},
        "sellable_coef": {"res": 0.9, "com": 0.85},
        "price_per_m2": {"res": 150000, "com": 180000},
        "cost_per_m2": 80000,
        "infra_cost_per_m2": 15000,
        "discount_rate_annual": 0.12,
        "duration_q": 18,
    }


@pytest.fixture
def client():
    """Фикстура FastAPI TestClient."""
    with TestClient(app) as test_client:
        yield test_client


def test_full_financial_flow(client):
    """Тест расчёта финансовой модели через новый API."""
    resp = client.post("/api/finance/calc", json=_sample_project_payload())
    assert resp.status_code == 200, resp.text
    payload = resp.json()

    assert "kpi" in payload
    assert "geometry" in payload
    assert "series" in payload
    assert payload["kpi"]["npv"] is not None
    assert payload["geometry"]["gfa"] > 0


def test_system_validation_endpoint(client):
    """Тест эндпоинта системной валидации."""
    resp = client.post("/api/system/validate")
    assert resp.status_code == 200, resp.text
    payload = resp.json()

    assert payload.get("status") == "success"
    assert "kpi" in payload
    assert "aggregates" in payload
