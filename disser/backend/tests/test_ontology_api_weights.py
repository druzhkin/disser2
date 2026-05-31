"""Тесты API endpoints для библиотеки весов."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_calculate_weights_endpoint():
    """
    Тест endpoint /ontology/weights/calculate.

    Проверяет что API:
    1. Принимает расстояния до инфраструктуры
    2. Возвращает рассчитанные МАИ веса
    3. Веса суммируются в 1.0
    """
    # Запрос с расстояниями
    request_data = {
        "infrastructure_distances": {
            "school_distance_m": 400,      # 5 мин пешей
            "clinic_distance_m": 800,      # 10 мин пешей
            "sport_distance_m": 1200,      # 15 мин пешей
            "retail_distance_m": 400,      # 5 мин пешей
            "office_distance_m": 1200      # 15 мин пешей
        },
        "walking_speed": 80
    }

    response = client.post("/api/ontology/weights/calculate", json=request_data)

    # Проверки
    assert response.status_code == 200, f"Failed with: {response.text}"

    data = response.json()
    assert "weights" in data

    weights = data["weights"]

    # Проверить что есть ключевые критерии
    assert "education" in weights
    assert "medical" in weights
    assert "sport" in weights
    assert "retail_msp" in weights  # retail_msp, не retail
    assert "jobs" in weights

    # Проверить что веса положительные
    for key, weight in weights.items():
        assert weight > 0, f"Weight for {key} is not positive: {weight}"

    # Проверить что веса нормализованы (сумма ≈ 1.0)
    total = sum(weights.values())
    assert abs(total - 1.0) < 0.01, f"Weights sum is {total}, expected 1.0"

    print("\nCalculated weights:")
    for key, weight in weights.items():
        print(f"  {key}: {weight:.4f}")
    print(f"  Total: {total:.4f}")


def test_calculate_weights_with_different_distances():
    """
    Тест что веса меняются при изменении расстояний.
    """
    # 1. Близкие расстояния
    request_close = {
        "infrastructure_distances": {
            "school_distance_m": 200,
            "clinic_distance_m": 200,
            "sport_distance_m": 200,
            "retail_distance_m": 200,
            "office_distance_m": 200
        }
    }

    # 2. Дальние расстояния
    request_far = {
        "infrastructure_distances": {
            "school_distance_m": 2000,
            "clinic_distance_m": 2000,
            "sport_distance_m": 2000,
            "retail_distance_m": 2000,
            "office_distance_m": 2000
        }
    }

    # Запросы
    response_close = client.post("/api/ontology/weights/calculate", json=request_close)
    response_far = client.post("/api/ontology/weights/calculate", json=request_far)

    assert response_close.status_code == 200
    assert response_far.status_code == 200

    weights_close = response_close.json()["weights"]
    weights_far = response_far.json()["weights"]

    # Веса должны различаться
    # (close будет иметь более высокие значения за счет меньших расстояний)
    print("\nWeights comparison:")
    print("Close distances:")
    for key, weight in weights_close.items():
        print(f"  {key}: {weight:.4f}")
    print("Far distances:")
    for key, weight in weights_far.items():
        print(f"  {key}: {weight:.4f}")

    # Проверить что хотя бы один вес изменился
    assert weights_close != weights_far, "Weights should differ for different distances"


def test_calculate_weights_missing_data():
    """
    Тест что endpoint корректно обрабатывает неполные данные.
    """
    # Запрос с пустыми расстояниями
    request_data = {
        "infrastructure_distances": {}
    }

    response = client.post("/api/ontology/weights/calculate", json=request_data)

    # Должен вернуть 200 с дефолтными весами
    assert response.status_code == 200

    data = response.json()
    assert "weights" in data

    print("\nDefault weights (no infrastructure data):")
    for key, weight in data["weights"].items():
        print(f"  {key}: {weight:.4f}")


# NOTE: test_load_weights_from_excel требует файл Excel.
# Для полного E2E теста нужно создать тестовый Excel файл.
# Пока оставим этот тест закомментированным:

# def test_load_weights_from_excel():
#     """
#     E2E тест загрузки библиотеки из Excel.
#     Требует тестовый Excel файл.
#     """
#     with open("test_weights.xlsx", "rb") as f:
#         files = {"file": ("test_weights.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
#         response = client.post("/api/ontology/weights/load-from-excel", files=files)
#
#     assert response.status_code == 200
#     data = response.json()
#     assert data["status"] in ["success", "success_memory"]
#     assert data["weights_count"] > 0

