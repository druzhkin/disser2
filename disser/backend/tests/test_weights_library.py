"""Тесты для библиотеки весов онтологии."""

import pytest
from backend.modules.ontology.weights_library import WeightsLibrary
from backend.modules.ontology.weights_matcher import WeightsMatcher


def test_default_weights_structure():
    """Проверяет дефолтную структуру весов."""
    library = WeightsLibrary()
    weights = library._get_default_weights_structure()

    # Проверка структуры
    assert "location" in weights
    assert "окружение" in weights["location"]
    assert "позитивное" in weights["location"]["окружение"]

    # Проверка конкретных весов (из диссертации)
    education_weight = weights["location"]["окружение"]["позитивное"]["до_5_мин_пешей"]["образование"]
    assert abs(education_weight - 0.499386) < 0.0001

    medical_weight = weights["location"]["окружение"]["позитивное"]["до_5_мин_пешей"]["медицина"]
    assert abs(medical_weight - 0.258325) < 0.0001

    sport_weight = weights["location"]["окружение"]["позитивное"]["до_5_мин_пешей"]["спорт"]
    assert abs(sport_weight - 0.133971) < 0.0001

    print("\n✅ Дефолтная структура весов корректна:")
    print(f"  - Образование (до 5 мин): {education_weight}")
    print(f"  - Медицина (до 5 мин): {medical_weight}")
    print(f"  - Спорт (до 5 мин): {sport_weight}")


def test_count_weights():
    """Проверяет подсчет количества весов."""
    library = WeightsLibrary()
    weights = library._get_default_weights_structure()

    count = library.count_weights(weights)

    # В дефолтной структуре:
    # 3 категории доступности × 5 критериев = 15 весов
    assert count == 15

    print(f"\n✅ Количество весов в библиотеке: {count}")


def test_get_weight():
    """Проверяет получение веса из библиотеки."""
    library = WeightsLibrary()
    library._weights = library._get_default_weights_structure()

    # Получить вес образования для доступности до 5 мин
    weight = library.get_weight(
        category="location",
        subcategory="окружение",
        accessibility="до_5_мин_пешей",
        criterion="образование"
    )

    assert weight is not None
    assert abs(weight - 0.499386) < 0.0001

    print(f"\n✅ Получен вес из библиотеки: {weight}")


def test_meters_to_accessibility():
    """Проверяет преобразование метров в категории доступности."""
    matcher = WeightsMatcher()

    # До 5 минут (400м при скорости 80м/мин)
    assert matcher._meters_to_accessibility(400) == "до_5_мин_пешей"

    # До 10 минут (800м)
    assert matcher._meters_to_accessibility(800) == "до_10_мин_пешей"

    # Более 15 минут (1200м+)
    assert matcher._meters_to_accessibility(1500) == "более_15_мин_пешей"

    print("\n✅ Преобразование метров → доступность:")
    print(f"  - 400м = {matcher._meters_to_accessibility(400)}")
    print(f"  - 800м = {matcher._meters_to_accessibility(800)}")
    print(f"  - 1500м = {matcher._meters_to_accessibility(1500)}")


def test_match_infrastructure_weights():
    """Проверяет поиск весов по данным участка."""
    matcher = WeightsMatcher()

    # Данные участка
    plot_data = {
        "school_distance_m": 400,   # До 5 мин пешей
        "clinic_distance_m": 800,   # До 10 мин пешей
        "sport_distance_m": 1500,   # Более 15 мин пешей
        "retail_distance_m": 300,   # До 5 мин
        "office_distance_m": 1200   # Более 15 мин
    }

    weights = matcher.match_infrastructure_weights(plot_data)

    # Проверка что веса найдены
    assert "education" in weights
    assert "medical" in weights
    assert "sport" in weights
    assert "retail_msp" in weights
    assert "jobs" in weights

    # Веса должны быть из библиотеки, НЕ дефолтные константы
    assert abs(weights["education"] - 0.499386) < 0.0001  # Из библиотеки
    assert abs(weights["medical"] - 0.258325) < 0.0001    # Из библиотеки

    print("\n✅ Найдены веса для участка:")
    for criterion, weight in weights.items():
        print(f"  - {criterion}: {weight:.6f}")


def test_integration_weights_flow():
    """
    Интеграционный тест: полный поток от загрузки до применения.
    """
    # 1. Создать библиотеку
    library = WeightsLibrary()
    library._weights = library._get_default_weights_structure()

    # 2. Создать matcher
    matcher = WeightsMatcher()
    matcher.library._weights = library._weights

    # 3. Данные участка (пример из диссертации)
    plot_data = {
        "school_distance_m": 800,    # 10 мин пешей
        "clinic_distance_m": 1200,   # 15 мин пешей
        "sport_distance_m": 1600,    # 20 мин пешей
        "retail_distance_m": 400,    # 5 мин пешей
        "office_distance_m": 1000    # 12.5 мин пешей
    }

    # 4. Найти веса
    weights = matcher.match_infrastructure_weights(plot_data)

    # 5. Проверки
    assert len(weights) == 5
    assert all(isinstance(w, float) for w in weights.values())
    assert all(w > 0 for w in weights.values())

    # 6. Вывод результата
    print("\n" + "="*60)
    print("ИНТЕГРАЦИОННЫЙ ТЕСТ: Полный поток работы библиотеки весов")
    print("="*60)

    print("\n📍 ВХОДНЫЕ ДАННЫЕ (участок):")
    for key, value in plot_data.items():
        minutes = value / 80  # Преобразование в минуты
        accessibility = matcher._meters_to_accessibility(value)
        print(f"  - {key}: {value}м ({minutes:.1f} мин пешей) → {accessibility}")

    print("\n⚖️  НАЙДЕННЫЕ ВЕСА из библиотеки:")
    for criterion, weight in weights.items():
        print(f"  - {criterion}: {weight:.6f}")

    print("\n✅ Интеграционный тест PASSED")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ БИБЛИОТЕКИ ВЕСОВ ОНТОЛОГИИ")
    print("="*60)

    test_default_weights_structure()
    test_count_weights()
    test_get_weight()
    test_meters_to_accessibility()
    test_match_infrastructure_weights()
    test_integration_weights_flow()

    print("\n" + "="*60)
    print("ВСЕ ТЕСТЫ PASSED ✅")
    print("="*60)

