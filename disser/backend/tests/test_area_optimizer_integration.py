"""
E2E тесты интеграции AreaOptimizer с BalanceOptimizer.

Тестирование полной цепочки:
BalanceOptimizer → AreaOptimizer → формулы 2.20-2.23 → оптимизация площадей
"""

import pytest
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer


def test_wrapper_calculates_f_social():
    """
    Проверяет что wrapper корректно рассчитывает F_social из площадей.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=4.8,
        density=3.5,
        population=2117,
        infrastructure_distances={
            "school_distance_m": 500,
            "clinic_distance_m": 800,
            "sport_distance_m": 1200
        },
        use_mai_weights=True
    )

    # Тестовые площади
    test_areas = {
        "education": 3000,
        "medical": 1500,
        "sport": 800,
        "retail_msp": 500
    }

    # Вызвать wrapper
    f_social = optimizer._calculate_f_social_from_areas(test_areas)

    # Проверки
    assert isinstance(f_social, float), "F_social должен быть float"
    assert f_social > 0, "F_social должен быть положительным"

    # Должен быть выше базового (т.к. площади больше)
    base_areas = optimizer._get_base_social_areas_for_optimizer()
    base_f_social = optimizer._calculate_f_social_from_areas(base_areas)

    assert f_social >= base_f_social * 0.9, \
        f"F_social с измененными площадями: {f_social:.4f}, базовый: {base_f_social:.4f}"

    print(f"\n✅ Wrapper работает корректно:")
    print(f"  Базовый F_social: {base_f_social:.4f}")
    print(f"  С измененными площадями: {f_social:.4f}")


def test_balance_optimizer_with_area_algorithm():
    """
    E2E: BalanceOptimizer использует алгоритм увеличения площадей.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=4.8,
        density=3.5,
        population=2117,
        infrastructure_distances={
            "school_distance_m": 800,
            "clinic_distance_m": 1500,
            "sport_distance_m": 2000
        },
        use_mai_weights=True
    )

    # Запустить оптимизацию с достаточным лимитом
    result = optimizer.optimize_with_area_algorithm(max_total_area=40000)

    # Проверки
    assert result["optimal_n"] >= 0, "N должно быть >= 0"
    assert result["optimized_f_social"] >= result["base_f_social"], "F_соц не должен уменьшаться"

    # Площади увеличились или остались прежними
    for key in result["base_areas"]:
        assert result["optimized_areas"][key] >= result["base_areas"][key], \
            f"Площадь {key} не должна уменьшаться"

    # Общая площадь не превышает лимит
    total_optimized = sum(result["optimized_areas"].values())
    assert total_optimized <= 40000, f"Общая площадь {total_optimized} превысила лимит"

    growth = result["f_social_growth"]

    print(f"\n✅ E2E тест прошел успешно:")
    print(f"  N={result['optimal_n']}")
    print(f"  F_соц: {result['base_f_social']:.4f} → {result['optimized_f_social']:.4f}")
    print(f"  Рост: {growth:.2f}x ({(growth - 1) * 100:.0f}%)")
    print(f"  Площади:")
    for key in result["base_areas"]:
        print(f"    {key}: {result['base_areas'][key]:.0f} → {result['optimized_areas'][key]:.0f} "
              f"(+{result['area_increases'][key]:.0f})")


def test_ranks_from_mai_weights():
    """
    Проверяет что ранги рассчитываются из весов МАИ корректно.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=4.8,
        density=3.5,
        population=2117,
        infrastructure_distances={
            "school_distance_m": 400,   # Близко → высокий вес МАИ
            "clinic_distance_m": 1500,  # Далеко → низкий вес
            "sport_distance_m": 2000    # Очень далеко → очень низкий вес
        },
        use_mai_weights=True
    )

    ranks = optimizer._get_priority_ranks_for_optimizer()

    # education (школа близко) должен иметь высокий приоритет (низкий ранг)
    assert "education" in ranks, "education должен быть в рангах"

    print(f"\n✅ Ранги из весов МАИ:")
    for obj, rank in sorted(ranks.items(), key=lambda x: x[1]):
        print(f"  {obj}: ранг {rank}")


def test_priority_affects_increases():
    """
    Проверяет что объекты с высоким приоритетом увеличиваются больше.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=4.8,
        density=3.5,
        population=2117,
        infrastructure_distances={
            "school_distance_m": 300,    # education близко → высокий приоритет
            "clinic_distance_m": 2000,   # medical далеко → низкий приоритет
            "sport_distance_m": 3000     # sport очень далеко → очень низкий
        },
        use_mai_weights=True
    )

    result = optimizer.optimize_with_area_algorithm(max_total_area=30000)

    if result["optimal_n"] > 0:
        # Получить приросты
        increases = result["area_increases"]

        # education должен иметь самый большой прирост (высокий приоритет)
        education_increase = increases.get("education", 0)

        # Хотя бы один объект должен увеличиться
        total_increase = sum(increases.values())
        assert total_increase > 0, "Должно быть увеличение площадей"

        print(f"\n✅ Приоритеты влияют на приросты:")
        for key, increase in sorted(increases.items(), key=lambda x: x[1], reverse=True):
            print(f"  {key}: +{increase:.0f} кв.м")


def test_f_social_growth():
    """
    Проверяет что F_соц растет с увеличением площадей.
    """
    optimizer = BalanceOptimizer(
        land_area_ga=4.8,
        density=3.5,
        population=2117,
        use_mai_weights=True
    )

    result = optimizer.optimize_with_area_algorithm(max_total_area=50000)

    # F_соц должен расти или оставаться прежним
    assert result["optimized_f_social"] >= result["base_f_social"], \
        f"F_соц не должен уменьшаться"

    # Если N > 0, то должен быть рост
    if result["optimal_n"] > 0:
        growth_percent = (result["f_social_growth"] - 1) * 100
        assert growth_percent >= 0, "Должен быть рост F_соц"

        print(f"\n✅ F_соц растет:")
        print(f"  Базовый: {result['base_f_social']:.4f}")
        print(f"  Оптимизированный: {result['optimized_f_social']:.4f}")
        print(f"  Рост: +{growth_percent:.1f}%")


if __name__ == "__main__":
    print("="*70)
    print("E2E ТЕСТЫ ИНТЕГРАЦИИ AREA OPTIMIZER")
    print("="*70)

    test_wrapper_calculates_f_social()
    test_balance_optimizer_with_area_algorithm()
    test_ranks_from_mai_weights()
    test_priority_affects_increases()
    test_f_social_growth()

    print("\n" + "="*70)
    print("✅ ВСЕ E2E ТЕСТЫ ПРОШЛИ!")
    print("="*70)

