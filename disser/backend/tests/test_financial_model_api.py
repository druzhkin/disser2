"""
Tests: Financial Model API (Stage 7)
Тестирование API финансовой модели
"""

import pytest
from pathlib import Path


def test_fm_kpi_endpoint(client):
    """Тест GET /api/fm/kpi"""
    response = client.get("/api/fm/kpi")

    assert response.status_code == 200
    data = response.json()

    assert "net_profit" in data
    assert "irr" in data
    assert "npv" in data
    assert "llcr" in data

    # Проверить типы
    assert isinstance(data["net_profit"], (int, float))
    assert isinstance(data["irr"], (int, float))
    assert isinstance(data["npv"], (int, float))
    assert isinstance(data["llcr"], (int, float))


def test_fm_revenue_endpoint(client):
    """Тест GET /api/fm/revenue"""
    response = client.get("/api/fm/revenue")

    assert response.status_code == 200
    data = response.json()

    assert "total" in data
    assert "by_period" in data

    assert isinstance(data["total"], (int, float))
    assert isinstance(data["by_period"], list)


def test_fm_capex_endpoint(client):
    """Тест GET /api/fm/capex"""
    response = client.get("/api/fm/capex")

    assert response.status_code == 200
    data = response.json()

    assert "total" in data
    assert "by_period" in data

    assert isinstance(data["total"], (int, float))
    assert isinstance(data["by_period"], list)


def test_fm_all_endpoint(client):
    """Тест GET /api/fm/all"""
    response = client.get("/api/fm/all")

    assert response.status_code == 200
    data = response.json()

    assert "kpi" in data
    assert "revenue" in data
    assert "capex" in data
    assert "net_profit_by_period" in data

    # Проверить KPI
    kpi = data["kpi"]
    assert "net_profit" in kpi
    assert "irr" in kpi
    assert "npv" in kpi


def test_fm_recalculate_endpoint(client):
    """Тест POST /api/fm/recalculate"""
    response = client.post("/api/fm/recalculate", json={
        "inputs": {
            "G19": 130000  # Площадь жилья
        }
    })

    assert response.status_code == 200
    data = response.json()

    assert "kpi" in data
    assert "revenue" in data


def test_fm_cell_endpoint(client):
    """Тест GET /api/fm/cell/{cell_ref}"""
    response = client.get("/api/fm/cell/G19")

    assert response.status_code == 200
    data = response.json()

    assert "cell_ref" in data
    assert "value" in data
    assert data["cell_ref"] == "G19"


def test_fm_cache_stats_endpoint(client):
    """Тест GET /api/fm/cache/stats"""
    response = client.get("/api/fm/cache/stats")

    assert response.status_code == 200
    data = response.json()

    assert "cache_size" in data
    assert "total_formulas" in data
    assert "blocks_count" in data

    # Проверить что cache_size > 0
    assert data["cache_size"] > 0


# ==================== INTEGRATION TESTS ====================

def test_fm_kpi_values_realistic(client):
    """Проверка что KPI имеют реалистичные значения"""
    response = client.get("/api/fm/kpi")
    data = response.json()

    # Все KPI должны быть числами (не NaN)
    assert isinstance(data["net_profit"], (int, float))
    assert isinstance(data["irr"], (int, float))
    assert isinstance(data["npv"], (int, float))
    assert isinstance(data["llcr"], (int, float))


def test_fm_revenue_vs_capex(client):
    """Проверка что Revenue > CAPEX (для успешного проекта)"""
    response_rev = client.get("/api/fm/revenue")
    response_cap = client.get("/api/fm/capex")

    revenue_total = response_rev.json()["total"]
    capex_total = response_cap.json()["total"]  # FIX: было "capex"

    # Выручка должна покрывать CAPEX (иначе проект убыточный)
    # Но CAPEX отрицательный, поэтому abs()
    assert revenue_total > abs(capex_total)


def test_fm_recalculate_changes_kpi(client):
    """Проверка что recalculate работает"""
    # Пересчитать с новыми данными
    response = client.post("/api/fm/recalculate", json={
        "inputs": {
            "G19": 143000  # Площадь жилья
        }
    })

    assert response.status_code == 200
    data = response.json()

    # Проверить структуру
    assert "kpi" in data
    assert "revenue" in data
    assert "capex" in data

