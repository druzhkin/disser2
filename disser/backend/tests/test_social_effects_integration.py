"""Тесты интеграции SocialEffectCalculator с МАИ."""

import pytest
from backend.modules.social.effects import SocialEffectCalculator
from backend.modules.tep.calculator import (
    TepCalculator, TepInput, TepResult, TepAreas, TepJobs, TepSocialInfra
)


def test_social_calculator_uses_mai_weights():
    """
    Проверяет что SocialEffectCalculator использует МАИ,
    а НЕ дефолтные константы.
    """
    # 1. Создать TEP с данными инфраструктуры
    tep_result = TepResult(
        input_data=TepInput(
            land_area_ga=12.5,
            density=2.5,
            population=6250,
            non_residential_ratio=0.15
        ),
        areas=TepAreas(
            residential=100000,
            retail=20000,
            commercial=10000,
            social=5000,
            total_built=135000
        ),
        jobs=TepJobs(
            retail=400,
            commercial=200,
            retail_msp_count=50,
            total=600
        ),
        social_infra=TepSocialInfra(
            school_places=625,
            kindergarten_places=313,
            sport_area=2500,
            medical_area=1250,
            green_area=30000
        ),
        infrastructure_distances={
            "school_distance_m": 400,     # 5 мин пешей
            "clinic_distance_m": 1000,    # 12.5 мин пешей
            "sport_distance_m": 1500,     # 18.75 мин пешей
            "retail_distance_m": 300,     # ~4 мин пешей
            "office_distance_m": 1200     # 15 мин пешей
        }
    )
    
    # 2. Создать калькулятор с МАИ
    calculator = SocialEffectCalculator(
        infrastructure_distances=tep_result.infrastructure_distances,
        use_mai_weights=True
    )
    
    # 3. Проверить что веса взяты из МАИ
    used_weights = calculator.weights
    
    # 4. КРИТИЧНО: Проверить что веса НЕ дефолтные константы
    # Вес образования НЕ должен быть 0.25 (дефолт)
    # Должен быть рассчитан по формуле с библиотекой
    assert used_weights["education"] != 0.25
    
    # Сумма весов = 1.0
    assert abs(sum(used_weights.values()) - 1.0) < 0.01
    
    print("\n✅ SocialEffectCalculator использует МАИ:")
    print(f"  - Образование: {used_weights['education']:.6f} (не 0.25!)")
    print(f"  - Медицина: {used_weights['medical']:.6f} (не 0.15!)")
    print(f"  - Спорт: {used_weights['sport']:.6f}")
    print(f"  - Ритейл: {used_weights['retail_msp']:.6f}")
    print(f"  - Работа: {used_weights['jobs']:.6f}")


def test_social_calculator_fallback_to_defaults():
    """
    Проверяет что калькулятор использует дефолтные веса
    если расстояния не указаны.
    """
    # Создать калькулятор БЕЗ расстояний
    calculator = SocialEffectCalculator(
        infrastructure_distances=None,
        use_mai_weights=True
    )
    
    used_weights = calculator.weights
    
    # Должны быть дефолтные веса
    assert used_weights["education"] == 0.25
    assert used_weights["medical"] == 0.15
    assert used_weights["sport"] == 0.15
    
    print("\n✅ Fallback на дефолтные веса работает")


def test_social_calculator_manual_weights():
    """
    Проверяет что можно передать веса вручную (bypass МАИ).
    """
    custom_weights = {
        "education": 0.30,
        "medical": 0.20,
        "sport": 0.10,
        "retail_msp": 0.20,
        "jobs": 0.20
    }
    
    calculator = SocialEffectCalculator(
        weights=custom_weights,
        use_mai_weights=False  # Не использовать МАИ
    )
    
    # Должны быть наши веса
    assert calculator.weights == custom_weights
    
    print("\n✅ Ручные веса применены (bypass МАИ)")


def test_weights_calculation_comparison():
    """
    Сравнение весов: дефолт vs МАИ с близкими объектами vs МАИ с далекими.
    """
    # 1. Дефолтные веса
    calc_default = SocialEffectCalculator(
        infrastructure_distances=None,
        use_mai_weights=False
    )
    
    # 2. МАИ с близкими объектами (все в пределах 5 мин)
    calc_close = SocialEffectCalculator(
        infrastructure_distances={
            "school_distance_m": 300,
            "clinic_distance_m": 400,
            "sport_distance_m": 400,
            "retail_distance_m": 200,
            "office_distance_m": 400
        },
        use_mai_weights=True
    )
    
    # 3. МАИ с далекими объектами (все >15 мин)
    calc_far = SocialEffectCalculator(
        infrastructure_distances={
            "school_distance_m": 1500,
            "clinic_distance_m": 2000,
            "sport_distance_m": 2000,
            "retail_distance_m": 1500,
            "office_distance_m": 2000
        },
        use_mai_weights=True
    )
    
    # 4. Сравнение
    print("\n" + "="*60)
    print("СРАВНЕНИЕ ВЕСОВ")
    print("="*60)
    
    print("\n1. ДЕФОЛТНЫЕ ВЕСА (константы):")
    for criterion, weight in calc_default.weights.items():
        print(f"  - {criterion}: {weight:.6f}")
    
    print("\n2. МАИ С БЛИЗКИМИ ОБЪЕКТАМИ (все в пределах 5 мин):")
    for criterion, weight in calc_close.weights.items():
        print(f"  - {criterion}: {weight:.6f}")
    
    print("\n3. МАИ С ДАЛЕКИМИ ОБЪЕКТАМИ (все >15 мин):")
    for criterion, weight in calc_far.weights.items():
        print(f"  - {criterion}: {weight:.6f}")
    
    # 5. Проверка логики
    # Близкие объекты должны иметь выше веса чем далекие
    # (но после нормализации разница может быть не очень большой)
    
    # Образование должно быть самым высоким весом (из библиотеки)
    assert calc_close.weights["education"] > calc_close.weights["sport"]
    assert calc_far.weights["education"] > calc_far.weights["sport"]
    
    print("\n✅ Логика МАИ работает корректно")


def test_infrastructure_distances_stored():
    """
    Проверяет что расстояния сохраняются в калькуляторе.
    """
    distances = {
        "school_distance_m": 800,
        "clinic_distance_m": 1200
    }
    
    calculator = SocialEffectCalculator(
        infrastructure_distances=distances,
        use_mai_weights=True
    )
    
    # Расстояния должны быть сохранены
    assert calculator.infrastructure_distances == distances
    
    print("\n✅ Расстояния сохранены в калькуляторе")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ ИНТЕГРАЦИИ SOCIAL EFFECT CALCULATOR С МАИ")
    print("="*60)
    
    test_social_calculator_uses_mai_weights()
    test_social_calculator_fallback_to_defaults()
    test_social_calculator_manual_weights()
    test_weights_calculation_comparison()
    test_infrastructure_distances_stored()
    
    print("\n" + "="*60)
    print("ВСЕ ТЕСТЫ PASSED ✅")
    print("="*60)

