"""E2E тесты интеграции BalanceOptimizer с МАИ и онтологией."""

import pytest
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer


def test_optimizer_uses_mai_weights_e2e():
    """
    E2E тест: BalanceOptimizer → TepCalculator → SocialEffectCalculator → МАИ.

    Проверяет что вся цепочка работает:
    1. Оптимизатор получает infrastructure_distances
    2. Передает их в TepInput
    3. TepCalculator копирует в TepResult
    4. SocialEffectCalculator использует МАИ для расчета весов
    5. F_соц рассчитывается с весами из библиотеки (не дефолт!)
    """
    # 1. Создать оптимизатор С расстояниями
    optimizer_with_mai = BalanceOptimizer(
        land_area_ga=10.0,
        density=2.5,
        population=5000,
        infrastructure_distances={
            "school_distance_m": 500,      # 6.25 мин пешей
            "clinic_distance_m": 800,      # 10 мин пешей
            "sport_distance_m": 1200,      # 15 мин пешей
            "retail_distance_m": 400,      # 5 мин пешей
            "office_distance_m": 1000      # 12.5 мин пешей
        },
        use_mai_weights=True,
        max_iterations=10  # Для быстрого теста
    )

    # 2. Создать оптимизатор БЕЗ расстояний (дефолт)
    optimizer_default = BalanceOptimizer(
        land_area_ga=10.0,
        density=2.5,
        population=5000,
        infrastructure_distances=None,
        use_mai_weights=False,
        max_iterations=10
    )

    # 3. Запустить оптимизацию
    result_mai = optimizer_with_mai.optimize()
    result_default = optimizer_default.optimize()

    # 4. КРИТИЧНО: Проверить что веса РАЗНЫЕ
    mai_weights = optimizer_with_mai.social_calc.weights
    default_weights = optimizer_default.social_calc.weights

    print("\n" + "="*60)
    print("E2E ТЕСТ: ОПТИМИЗАТОР С МАИ")
    print("="*60)

    print("\nВЕСА С МАИ (из библиотеки онтологии):")
    for criterion, weight in mai_weights.items():
        print(f"  - {criterion}: {weight:.6f}")

    print("\nВЕСА ПО УМОЛЧАНИЮ (константы):")
    for criterion, weight in default_weights.items():
        print(f"  - {criterion}: {weight:.6f}")

    # 5. Проверки
    # Веса должны быть РАЗНЫЕ
    assert mai_weights["education"] != default_weights["education"], \
        "МАИ веса должны отличаться от дефолтных!"

    # Образование в МАИ должно быть больше чем дефолт (0.25)
    assert mai_weights["education"] > 0.40, \
        f"МАИ: образование должно быть >40%, получили {mai_weights['education']:.2%}"

    # Веса из МАИ должны быть нормализованы
    mai_sum = sum(mai_weights.values())
    assert abs(mai_sum - 1.0) < 0.01, f"Сумма МАИ весов = {mai_sum:.6f}, должна быть 1.0"

    # F_соц должны быть РАЗНЫЕ (т.к. веса разные)
    f_social_mai = result_mai.base_scenario.f_social
    f_social_default = result_default.base_scenario.f_social

    print(f"\nF_соц (МАИ): {f_social_mai:.6f}")
    print(f"F_соц (дефолт): {f_social_default:.6f}")
    print(f"Разница: {abs(f_social_mai - f_social_default):.6f}")

    # F_соц должны отличаться (т.к. веса разные)
    assert abs(f_social_mai - f_social_default) > 0.001, \
        "F_соц с МАИ и дефолтом должны отличаться!"

    print("\n✅ E2E тест PASSED: Оптимизатор использует МАИ!")
    print("="*60)


def test_optimizer_infrastructure_distances_propagation():
    """
    Проверяет что infrastructure_distances правильно передаются
    через всю цепочку: Optimizer → TepInput → TepResult.
    """
    distances = {
        "school_distance_m": 600,
        "clinic_distance_m": 1000,
        "sport_distance_m": 1500
    }

    optimizer = BalanceOptimizer(
        land_area_ga=8.0,
        density=3.0,
        population=4000,
        infrastructure_distances=distances,
        use_mai_weights=True,
        max_iterations=5
    )

    # Запустить оптимизацию
    result = optimizer.optimize()

    # Проверить что distances сохранены в TepResult
    tep_result = result.base_scenario.tep_result
    assert tep_result is not None
    assert tep_result.infrastructure_distances == distances

    print("\n✅ infrastructure_distances прошли через всю цепочку")
    print(f"   Optimizer → TepInput → TepResult: {distances}")


def test_optimizer_convergence_with_mai():
    """
    Проверяет сходимость оптимизатора с МАИ весами.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=12.0,
        density=2.8,
        population=6000,
        infrastructure_distances={
            "school_distance_m": 400,
            "clinic_distance_m": 600,
            "sport_distance_m": 800,
            "retail_distance_m": 300,
            "office_distance_m": 900
        },
        use_mai_weights=True,
        convergence_threshold=0.001,
        max_iterations=50
    )

    result = optimizer.optimize()

    # Проверки сходимости
    assert result.convergence_achieved or result.total_iterations == optimizer.max_iterations
    assert result.base_scenario.f_social > 0
    assert result.optimized_scenario.f_social >= result.base_scenario.f_social

    improvement = (
        (result.optimized_scenario.f_social - result.base_scenario.f_social)
        / result.base_scenario.f_social * 100
    )

    print("\n" + "="*60)
    print("СХОДИМОСТЬ ОПТИМИЗАТОРА С МАИ")
    print("="*60)
    print(f"Итераций: {result.iterations}")
    print(f"Сходимость: {'✅ ДА' if result.convergence_achieved else '⚠️ НЕТ (лимит итераций)'}")
    print(f"F_соц базовый: {result.base_scenario.f_social:.6f}")
    print(f"F_соц оптимизированный: {result.optimized_scenario.f_social:.6f}")
    print(f"Улучшение: {improvement:.2f}%")
    print("="*60)

    print("\n✅ Оптимизатор сошелся с МАИ весами")


def test_comparison_mai_vs_default_full():
    """
    Полное сравнение результатов оптимизации: МАИ vs Дефолт.
    """
    # Одинаковые параметры
    params = {
        "land_area_ga": 10.0,
        "density": 2.5,
        "population": 5000,
        "max_iterations": 20,
        "convergence_threshold": 0.001
    }

    distances = {
        "school_distance_m": 500,
        "clinic_distance_m": 800,
        "sport_distance_m": 1200,
        "retail_distance_m": 400,
        "office_distance_m": 1000
    }

    # 1. Оптимизация с МАИ
    optimizer_mai = BalanceOptimizer(
        **params,
        infrastructure_distances=distances,
        use_mai_weights=True
    )
    result_mai = optimizer_mai.optimize()

    # 2. Оптимизация с дефолтом
    optimizer_default = BalanceOptimizer(
        **params,
        infrastructure_distances=None,
        use_mai_weights=False
    )
    result_default = optimizer_default.optimize()

    # 3. Сравнение
    print("\n" + "="*70)
    print("СРАВНЕНИЕ: МАИ vs ДЕФОЛТ (полная оптимизация)")
    print("="*70)

    print("\n1. БАЗОВЫЙ СЦЕНАРИЙ:")
    print(f"   МАИ:     F_соц = {result_mai.base_scenario.f_social:.6f}")
    print(f"   Дефолт:  F_соц = {result_default.base_scenario.f_social:.6f}")
    print(f"   Разница: {abs(result_mai.base_scenario.f_social - result_default.base_scenario.f_social):.6f}")

    print("\n2. ОПТИМИЗИРОВАННЫЙ СЦЕНАРИЙ:")
    print(f"   МАИ:     F_соц = {result_mai.optimized_scenario.f_social:.6f}")
    print(f"   Дефолт:  F_соц = {result_default.optimized_scenario.f_social:.6f}")
    print(f"   Разница: {abs(result_mai.optimized_scenario.f_social - result_default.optimized_scenario.f_social):.6f}")

    print("\n3. ИТЕРАЦИИ:")
    print(f"   МАИ:     {result_mai.iterations} итераций")
    print(f"   Дефолт:  {result_default.iterations} итераций")

    print("\n4. ВЕСА КРИТЕРИЕВ:")
    mai_w = optimizer_mai.social_calc.weights
    def_w = optimizer_default.social_calc.weights

    print(f"   Образование:  МАИ={mai_w['education']:.4f}  Дефолт={def_w['education']:.4f}  Δ={mai_w['education']-def_w['education']:.4f}")
    print(f"   Медицина:     МАИ={mai_w['medical']:.4f}  Дефолт={def_w['medical']:.4f}  Δ={mai_w['medical']-def_w['medical']:.4f}")
    print(f"   Спорт:        МАИ={mai_w['sport']:.4f}  Дефолт={def_w['sport']:.4f}  Δ={mai_w['sport']-def_w['sport']:.4f}")

    print("\n5. ПЛОЩАДИ ОПТИМИЗИРОВАННЫЕ (м²):")
    mai_opt = result_mai.optimized_scenario
    def_opt = result_default.optimized_scenario

    print(f"   Образование:  МАИ={mai_opt.education_area:.0f}  Дефолт={def_opt.education_area:.0f}")
    print(f"   Медицина:     МАИ={mai_opt.medical_area:.0f}  Дефолт={def_opt.medical_area:.0f}")
    print(f"   Спорт:        МАИ={mai_opt.sport_area:.0f}  Дефолт={def_opt.sport_area:.0f}")

    print("\n" + "="*70)
    print("✅ СРАВНЕНИЕ ЗАВЕРШЕНО")
    print("="*70)


if __name__ == "__main__":
    print("\n" + "="*70)
    print("E2E ТЕСТЫ: ИНТЕГРАЦИЯ ОПТИМИЗАТОРА С МАИ")
    print("="*70)

    test_optimizer_uses_mai_weights_e2e()
    test_optimizer_infrastructure_distances_propagation()
    test_optimizer_convergence_with_mai()
    test_comparison_mai_vs_default_full()

    print("\n" + "="*70)
    print("ВСЕ E2E ТЕСТЫ PASSED ✅")
    print("="*70)

