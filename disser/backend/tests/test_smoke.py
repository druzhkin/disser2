"""Smoke tests — быстрая проверка критических компонентов."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    """Проверка /health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "krt-planning-system"}


def test_api_health_endpoint():
    """Проверка /api/health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200


def test_finance_calc_endpoint_exists():
    """Проверка что endpoint /api/finance/calc существует."""
    response = client.post("/api/finance/calc", json={})
    assert response.status_code != 404, "Endpoint не найден"


def test_import_finance_engine():
    """Проверка импорта финансового движка."""
    try:
        from backend.modules.finance.engine import run_full_model
        assert callable(run_full_model)
    except ImportError as e:
        pytest.fail(f"Не удалось импортировать финансовый движок: {e}")


def test_import_optimizer():
    """Проверка импорта оптимизатора."""
    try:
        from backend.modules.optimizer.optimizer import ProjectOptimizer
        assert ProjectOptimizer is not None
    except ImportError as e:
        pytest.fail(f"Не удалось импортировать оптимизатор: {e}")


@pytest.mark.skip(reason="Требуется тестовый JSON")
def test_finance_calc_basic():
    """Базовый тест расчёта финансовой модели."""
    payload = {
        "project": {
            "name": "Smoke Test",
            "site_area_ha": 10.0,
            "far": 2.0,
            "structure": {"res": 0.7, "com": 0.2, "soc": 0.1},
            "sellable_coef": {"res": 0.85, "com": 0.9},
            "duration_q": 18
        },
        "economics": {
            "price_per_m2": {"res": 250000, "com": 300000},
            "cost_per_m2": 120000,
            "infra_cost_per_m2": 15000,
            "discount_rate_annual": 0.20
        },
        "schedule": {
            "capex_distribution": [0.1] * 10 + [0.0] * 8,
            "revenue_distribution": [0.0] * 10 + [0.125] * 8
        }
    }
    
    response = client.post("/api/finance/calc", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "kpi" in data
    assert "npv" in data["kpi"]



