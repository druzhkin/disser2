"""Минимальные тесты API endpoint /finance/calc-with-social."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_calc_with_social_basic() -> None:
    """Базовый запрос работает."""
    response = client.post(
        "/api/finance/calc-with-social",
        params={
            "land_area_ga": 10.0,
            "density": 2.0,
            "population": 5000,
            "non_residential_ratio": 0.15,
        },
    )

    assert response.status_code == 200
    data = response.json()

    # Проверка структуры
    assert "tep" in data
    assert "social" in data
    assert "f_social" in data

    # F_соц в [0, 1]
    assert 0 <= data["f_social"] <= 1


def test_calc_with_social_components() -> None:
    """Компоненты F_соц присутствуют."""
    response = client.post(
        "/api/finance/calc-with-social",
        params={
            "land_area_ga": 12.5,
            "density": 2.5,
            "population": 6250,
        },
    )

    assert response.status_code == 200
    data = response.json()

    # 5 компонентов F_соц
    components = data["social"]["components"]
    assert "education" in components
    assert "retail_msp" in components
    assert "jobs" in components
    assert "sport" in components
    assert "medical" in components

    # Все компоненты в [0, 1]
    for key, value in components.items():
        assert 0 <= value <= 1, f"{key} не в диапазоне [0, 1]: {value}"

