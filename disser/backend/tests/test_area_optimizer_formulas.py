"""Тесты формул 2.20-2.23 для AreaOptimizer."""

import pytest
from backend.modules.optimizer.area_optimizer import AreaOptimizer


def test_formula_2_20_step_increments():
    """
    Проверяет формулу 2.20: X_шаг,i = 0.1 × X_баз,i

    Пример из задачи:
    - X_баз,dou = 2000 → X_шаг,dou = 200
    - X_баз,medical = 1230 → X_шаг,medical = 123
    - X_баз,sport = 741 → X_шаг,sport = 74.1
    """
    base_areas = {
        "education": 2000,
        "medical": 1230,
        "sport": 741
    }

    optimizer = AreaOptimizer(
        base_areas=base_areas,
        ranks={"education": 1, "medical": 2, "sport": 3}
    )

    step_increments = optimizer.step_increments

    # Проверка формулы 2.20
    assert abs(step_increments["education"] - 200.0) < 0.01
    assert abs(step_increments["medical"] - 123.0) < 0.01
    assert abs(step_increments["sport"] - 74.1) < 0.01

    print(f"\n✅ Формула 2.20 работает корректно:")
    for key, value in step_increments.items():
        print(f"   {key}: {base_areas[key]} → {value:.1f}")


def test_formula_2_21_lift_coefficients():
    """
    Проверяет формулу 2.21: K_i = R_i^(-1) = 1 / R_i

    Пример из задачи:
    - Ранг 1 → K = 1/1 = 1.0
    - Ранг 2 → K = 1/2 = 0.5
    - Ранг 3 → K = 1/3 = 0.333
    - Ранг 5 → K = 1/5 = 0.2
    """
    ranks = {
        "education": 1,
        "medical": 2,
        "sport": 3,
        "retail_msp": 5
    }

    optimizer = AreaOptimizer(
        base_areas={"education": 2000, "medical": 1230, "sport": 741, "retail_msp": 500},
        ranks=ranks
    )

    coeffs = optimizer.lift_coefficients

    # Проверка формулы 2.21
    assert abs(coeffs["education"] - 1.0) < 0.01      # 1/1 = 1.0
    assert abs(coeffs["medical"] - 0.5) < 0.01        # 1/2 = 0.5
    assert abs(coeffs["sport"] - 0.333) < 0.01        # 1/3 = 0.333
    assert abs(coeffs["retail_msp"] - 0.2) < 0.01     # 1/5 = 0.2

    print(f"\n✅ Формула 2.21 работает корректно:")
    for key, rank in ranks.items():
        print(f"   {key}: Ранг {rank} → K = {coeffs[key]:.3f}")


def test_formula_2_22_area_increases():
    """
    Проверяет формулу 2.22: ΔX_i = N × K_i × X_шаг,i

    Пример из задачи для N=5:
    - ΔX_dou = 5 × 1.0 × 200 = 1000
    - ΔX_medical = 5 × 0.5 × 123 = 307.5
    - ΔX_sport = 5 × 0.333 × 74.1 = 123.3
    """
    base_areas = {"education": 2000, "medical": 1230, "sport": 741}
    ranks = {"education": 1, "medical": 2, "sport": 3}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    # N = 5
    increases = optimizer.calculate_area_increases(n=5)

    # Ожидаемые значения из задачи
    expected = {
        "education": 1000.0,   # 5 × 1.0 × 200
        "medical": 307.5,      # 5 × 0.5 × 123
        "sport": 123.3         # 5 × 0.333 × 74.1
    }

    for key in expected:
        assert abs(increases[key] - expected[key]) < 5.0, \
            f"{key}: expected {expected[key]}, got {increases[key]}"

    print(f"\n✅ Формула 2.22 работает корректно (N=5):")
    for key, value in increases.items():
        print(f"   ΔX_{key} = {value:.1f} кв.м")


def test_formula_2_23_new_areas():
    """
    Проверяет формулу 2.23: X_нов,i = X_баз,i + ΔX_i

    Пример из задачи для N=5:
    - X_нов,dou = 2000 + 1000 = 3000
    - X_нов,medical = 1230 + 307.5 = 1537.5
    - X_нов,sport = 741 + 123.3 = 864.3
    """
    base_areas = {"education": 2000, "medical": 1230, "sport": 741}
    ranks = {"education": 1, "medical": 2, "sport": 3}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    # N = 5
    new_areas = optimizer.calculate_new_areas(n=5)

    # Ожидаемые значения из задачи
    expected = {
        "education": 3000.0,   # 2000 + 1000
        "medical": 1537.5,     # 1230 + 307.5
        "sport": 864.3         # 741 + 123.3
    }

    for key in expected:
        assert abs(new_areas[key] - expected[key]) < 5.0, \
            f"{key}: expected {expected[key]}, got {new_areas[key]}"

    print(f"\n✅ Формула 2.23 работает корректно (N=5):")
    for key in base_areas:
        print(f"   {key}: {base_areas[key]} → {new_areas[key]:.1f} (+{new_areas[key] - base_areas[key]:.1f})")


def test_formulas_chain_n0():
    """
    Проверяет цепочку формул для N=0 (базовое состояние).

    При N=0 все приросты должны быть 0, площади не меняются.
    """
    base_areas = {"education": 2000, "medical": 1230}
    ranks = {"education": 1, "medical": 2}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    # N = 0
    increases = optimizer.calculate_area_increases(n=0)
    new_areas = optimizer.calculate_new_areas(n=0)

    # Все приросты = 0
    for key in increases:
        assert abs(increases[key]) < 0.01

    # Площади не изменились
    for key in base_areas:
        assert abs(new_areas[key] - base_areas[key]) < 0.01

    print(f"\n✅ N=0: Площади не изменились (базовое состояние)")


def test_formulas_chain_n10():
    """
    Проверяет цепочку формул для N=10.
    """
    base_areas = {"education": 2000, "medical": 1230, "sport": 741}
    ranks = {"education": 1, "medical": 2, "sport": 3}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    # N = 10
    increases = optimizer.calculate_area_increases(n=10)
    new_areas = optimizer.calculate_new_areas(n=10)

    # Формула 2.22: ΔX_i = N × K_i × X_шаг,i
    # education: 10 × 1.0 × 200 = 2000
    # medical: 10 × 0.5 × 123 = 615
    # sport: 10 × 0.333 × 74.1 = 246.6

    assert abs(increases["education"] - 2000) < 5
    assert abs(increases["medical"] - 615) < 5
    assert abs(increases["sport"] - 246.6) < 5

    # Формула 2.23: X_нов,i = X_баз,i + ΔX_i
    assert abs(new_areas["education"] - 4000) < 5   # 2000 + 2000
    assert abs(new_areas["medical"] - 1845) < 5     # 1230 + 615
    assert abs(new_areas["sport"] - 987.6) < 5      # 741 + 246.6

    print(f"\n✅ N=10: Все формулы работают корректно")
    for key in base_areas:
        print(f"   {key}: {base_areas[key]} + {increases[key]:.1f} = {new_areas[key]:.1f}")


def test_priority_affects_increase():
    """
    Проверяет что объекты с высоким приоритетом увеличиваются БОЛЬШЕ.

    При одинаковых базовых площадях:
    - Ранг 1 должен увеличиться больше чем ранг 3
    - Соотношение K_1 / K_3 = 1.0 / 0.333 ≈ 3.0
    """
    base_areas = {"education": 2000, "sport": 2000}  # Одинаковые базовые площади
    ranks = {"education": 1, "sport": 3}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    increases = optimizer.calculate_area_increases(n=10)

    # education (K=1.0) должен увеличиться БОЛЬШЕ чем sport (K=0.333)
    assert increases["education"] > increases["sport"]

    # Соотношение: K_education / K_sport = 1.0 / 0.333 ≈ 3.0
    ratio = increases["education"] / increases["sport"]
    assert abs(ratio - 3.0) < 0.1

    print(f"\n✅ Приоритет работает корректно:")
    print(f"   education (ранг 1): +{increases['education']:.1f} кв.м")
    print(f"   sport (ранг 3): +{increases['sport']:.1f} кв.м")
    print(f"   Соотношение: {ratio:.2f}x")


def test_different_n_values():
    """
    Проверяет что приросты линейно зависят от N.

    ΔX(2N) должно быть в 2 раза больше чем ΔX(N).
    """
    base_areas = {"education": 2000}
    ranks = {"education": 1}

    optimizer = AreaOptimizer(base_areas=base_areas, ranks=ranks)

    increases_n5 = optimizer.calculate_area_increases(n=5)
    increases_n10 = optimizer.calculate_area_increases(n=10)

    # ΔX(N=10) должно быть в 2 раза больше чем ΔX(N=5)
    ratio = increases_n10["education"] / increases_n5["education"]
    assert abs(ratio - 2.0) < 0.01

    print(f"\n✅ Линейная зависимость от N:")
    print(f"   N=5:  ΔX = {increases_n5['education']:.1f}")
    print(f"   N=10: ΔX = {increases_n10['education']:.1f}")
    print(f"   Соотношение: {ratio:.2f}x")


if __name__ == "__main__":
    # Ручной запуск тестов
    print("="*70)
    print("ТЕСТЫ ФОРМУЛ 2.20-2.23")
    print("="*70)

    test_formula_2_20_step_increments()
    test_formula_2_21_lift_coefficients()
    test_formula_2_22_area_increases()
    test_formula_2_23_new_areas()
    test_formulas_chain_n0()
    test_formulas_chain_n10()
    test_priority_affects_increase()
    test_different_n_values()

    print("\n" + "="*70)
    print("✅ ВСЕ ТЕСТЫ ПРОШЛИ!")
    print("="*70)

