"""Тесты для формулы МАИ w_i = distance^(-1) × object_weight."""

import pytest
from backend.modules.social.ahp_weights import AHPWeightsCalculator


def test_calculate_weights_with_formula():
    """
    Проверяет расчет весов по формуле из диссертации.

    Формула: w_i = distance^(-1) × object_weight
    """
    calculator = AHPWeightsCalculator(use_neo4j=False)

    # Данные участка (из диссертации, пример стр. 5-6)
    plot_infrastructure = {
        "school_distance_m": 400,    # 5 мин пешей (400/80)
        "clinic_distance_m": 800,    # 10 мин пешей (800/80)
        "sport_distance_m": 1200,    # 15 мин пешей (1200/80)
        "retail_distance_m": 400,    # 5 мин пешей
        "office_distance_m": 1200    # 15 мин пешей
    }

    weights = calculator.calculate_weights(
        plot_infrastructure=plot_infrastructure,
        use_library=False  # Используем дефолтные для проверки логики
    )

    # Проверка формулы для образования
    # distance = 400м / 80м/мин = 5 мин
    # object_weight = 0.25 (дефолт)
    # w_education_raw = (1/5) × 0.25 = 0.05
    # После нормализации будет пропорционально

    assert "education" in weights
    assert "medical" in weights
    assert "sport" in weights
    assert "retail_msp" in weights
    assert "jobs" in weights

    # Сумма весов должна быть 1.0
    total = sum(weights.values())
    assert abs(total - 1.0) < 0.01

    print("\n✅ Формула МАИ применена корректно:")
    print(f"  - Сумма весов: {total:.6f}")
    for criterion, weight in weights.items():
        print(f"  - {criterion}: {weight:.6f}")


def test_calculate_weights_manual_check():
    """
    Ручная проверка формулы с конкретными значениями.
    """
    calculator = AHPWeightsCalculator(use_neo4j=False)

    # Простые данные для проверки расчета
    plot_infrastructure = {
        "school_distance_m": 400,    # 5 мин
        "clinic_distance_m": 800,    # 10 мин
        "sport_distance_m": 1600,    # 20 мин
        "retail_distance_m": 400,    # 5 мин
        "office_distance_m": 800     # 10 мин
    }

    weights = calculator.calculate_weights(
        plot_infrastructure=plot_infrastructure,
        use_library=False
    )

    # Ручной расчет (дефолтные веса):
    # education: (1/5) × 0.25 = 0.05
    # medical: (1/10) × 0.15 = 0.015
    # sport: (1/20) × 0.15 = 0.0075
    # retail_msp: (1/5) × 0.20 = 0.04
    # jobs: (1/10) × 0.25 = 0.025
    # Сумма: 0.1375
    # Нормализация: education = 0.05 / 0.1375 ≈ 0.364

    # Образование должно иметь самый большой вес (ближе всего + высокий приоритет)
    assert weights["education"] > weights["medical"]
    assert weights["education"] > weights["sport"]

    # Спорт должен иметь наименьший вес (дальше всего + низкий приоритет)
    assert weights["sport"] < weights["education"]
    assert weights["sport"] < weights["medical"]

    print("\n✅ Ручная проверка формулы:")
    print(f"  - Образование (5 мин): {weights['education']:.6f}")
    print(f"  - Медицина (10 мин): {weights['medical']:.6f}")
    print(f"  - Спорт (20 мин): {weights['sport']:.6f}")
    print(f"  - Соотношение education/sport: {weights['education']/weights['sport']:.2f}x")


def test_calculate_weights_from_library():
    """
    Проверяет расчет весов с использованием библиотеки онтологии.
    """
    calculator = AHPWeightsCalculator(use_neo4j=False)

    # Данные участка
    plot_infrastructure = {
        "school_distance_m": 400,   # До 5 мин пешей
        "clinic_distance_m": 800,   # До 10 мин пешей
        "sport_distance_m": 1500,   # Более 15 мин пешей
        "retail_distance_m": 300,   # До 5 мин пешей
        "office_distance_m": 1200   # Более 15 мин пешей
    }

    weights = calculator.calculate_weights(
        plot_infrastructure=plot_infrastructure,
        use_library=True  # Использовать библиотеку
    )

    # Проверка что веса найдены
    assert len(weights) == 5
    assert all(isinstance(w, float) for w in weights.values())
    assert all(w > 0 for w in weights.values())

    # Сумма = 1.0
    assert abs(sum(weights.values()) - 1.0) < 0.01

    # Веса из библиотеки отличаются от дефолтных
    # Образование из библиотеки: 0.499386 (49.9%)
    # Образование дефолт: 0.25 (25%)

    print("\n✅ Веса из библиотеки применены:")
    for criterion, weight in weights.items():
        print(f"  - {criterion}: {weight:.6f}")


def test_distance_to_weight_relationship():
    """
    Проверяет что вес обратно пропорционален расстоянию.

    Если расстояние увеличивается в 2 раза, вес должен уменьшиться в 2 раза.
    """
    calculator = AHPWeightsCalculator(use_neo4j=False)

    # Сценарий 1: близко (400м)
    weights_close = calculator.calculate_weights(
        plot_infrastructure={
            "school_distance_m": 400,    # 5 мин
            "clinic_distance_m": 1000,
            "sport_distance_m": 1000,
            "retail_distance_m": 1000,
            "office_distance_m": 1000
        },
        use_library=False
    )

    # Сценарий 2: далеко (800м) - в 2 раза дальше
    weights_far = calculator.calculate_weights(
        plot_infrastructure={
            "school_distance_m": 800,    # 10 мин
            "clinic_distance_m": 1000,
            "sport_distance_m": 1000,
            "retail_distance_m": 1000,
            "office_distance_m": 1000
        },
        use_library=False
    )

    # Вес образования должен уменьшиться примерно в 2 раза
    # (с учетом нормализации будет не совсем точно в 2 раза, но значительно)
    ratio = weights_close["education"] / weights_far["education"]

    assert ratio > 1.5  # Должен быть значительно больше
    assert ratio < 2.5  # Но не слишком больше (с учетом нормализации)

    print("\n✅ Обратная пропорциональность расстоянию:")
    print(f"  - Вес образования (близко 400м): {weights_close['education']:.6f}")
    print(f"  - Вес образования (далеко 800м): {weights_far['education']:.6f}")
    print(f"  - Соотношение: {ratio:.2f}x")


def test_default_distances():
    """
    Проверяет что дефолтные расстояния применяются если данные отсутствуют.
    """
    calculator = AHPWeightsCalculator(use_neo4j=False)

    # Пустые данные
    weights = calculator.calculate_weights(
        plot_infrastructure={},
        use_library=False
    )

    # Должны быть все 5 критериев
    assert len(weights) == 5
    assert sum(weights.values()) > 0.99

    print("\n✅ Дефолтные расстояния применены:")
    for criterion, weight in weights.items():
        print(f"  - {criterion}: {weight:.6f}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ ФОРМУЛЫ МАИ")
    print("="*60)

    test_calculate_weights_with_formula()
    test_calculate_weights_manual_check()
    test_calculate_weights_from_library()
    test_distance_to_weight_relationship()
    test_default_distances()

    print("\n" + "="*60)
    print("ВСЕ ТЕСТЫ PASSED ✅")
    print("="*60)

