"""Тесты API для финансовой модели FastAPI."""

import pytest
from fastapi.testclient import TestClient

from backend.main import app


def _sample_project_payload():
    return {
        "name": "Quarterly Case",
        "site_area_ha": 12.0,
        "far": 2.4,
        "structure": {"res": 0.65, "com": 0.25, "soc": 0.10},
        "sellable_coef": {"res": 0.92, "com": 0.8},
        "price_per_m2": {"res": 160000, "com": 200000},
        "cost_per_m2": 75000,
        "infra_cost_per_m2": 14000,
        "discount_rate_annual": 0.12,
        "duration_q": 18,
    }


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_calc_success(client):
    resp = client.post("/api/finance/calc", json=_sample_project_payload())
    assert resp.status_code == 200, resp.text
    data = resp.json()

    assert "kpi" in data
    assert "series" in data
    assert "geometry" in data
    assert data["kpi"]["npv"] is not None
    assert len(data["series"]["cashflow"]) == data["meta"]["duration_quarters"]


def test_calc_validation_error(client):
    resp = client.post("/api/finance/calc", json={})
    assert resp.status_code == 422


def test_system_validate_endpoint(client):
    resp = client.post("/api/system/validate")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] in {"success", "failed"}
