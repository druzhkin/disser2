"""Тесты BalanceOptimizer — оптимизация площадей по формулам 2.20-2.23."""

import pytest
from backend.modules.optimizer.balance_optimizer import (
    BalanceOptimizer,
    Scenario,
    IterationStep,
    BalanceOptimizerResult,
)


class TestBalanceOptimizerInitialization:
    """Тесты инициализации."""

    def test_initialization(self) -> None:
        """BalanceOptimizer инициализируется корректно."""
        optimizer = BalanceOptimizer(
            land_area_ga=12.5,
            density=2.5,
            population=6250,
        )

        assert optimizer.land_area_ga == 12.5
        assert optimizer.density == 2.5
        assert optimizer.population == 6250
        assert optimizer.convergence_threshold == 0.001
        assert optimizer.max_iterations == 100


class TestBaseScenario:
    """Тесты базового сценария."""

    def test_base_scenario_calculation(self) -> None:
        """Базовый сценарий рассчитывается корректно."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        base = optimizer._calculate_base_scenario()

        assert base.name == "Базовый"
        assert base.education_area > 0
        assert base.medical_area > 0
        assert base.sport_area > 0
        assert base.retail_area > 0
        assert base.f_social > 0
        assert 0 <= base.f_social <= 1


class TestRanksAndPriorities:
    """Тесты рангов и приоритетов."""

    def test_ranks_from_ahp(self) -> None:
        """Ранги критериев из МАИ корректны."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        ranks = optimizer._get_ranks_from_ahp()

        assert ranks["education"] == 1  # самый высокий
        assert ranks["medical"] == 2
        assert ranks["jobs"] == 3
        assert ranks["retail"] == 4
        assert ranks["sport"] == 5  # самый низкий
        assert len(ranks) == 5

    def test_priority_coefficients_calculation(self) -> None:
        """K_i = 1 / R_i (формула 2.21)."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        ranks = {"education": 1, "medical": 2, "sport": 5}
        coeffs = optimizer._calculate_priority_coefficients(ranks)

        assert coeffs["education"] == pytest.approx(1.0, abs=0.01)
        assert coeffs["medical"] == pytest.approx(0.5, abs=0.01)
        assert coeffs["sport"] == pytest.approx(0.2, abs=0.01)

    def test_priority_coefficients_inverse_to_ranks(self) -> None:
        """Коэффициенты обратны рангам: K_i = 1/R_i."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        ranks = optimizer._get_ranks_from_ahp()
        coeffs = optimizer._calculate_priority_coefficients(ranks)

        # Проверить для каждой категории
        for category, rank in ranks.items():
            expected_coeff = 1.0 / rank
            assert coeffs[category] == pytest.approx(expected_coeff, abs=0.01)


class TestIterationStep:
    """Тесты итеративного шага."""

    def test_iterate_step_formula_2_20(self) -> None:
        """Формула 2.20: S_i^(k+1) = S_i^(k) + ΔS × K_i."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            delta_s=100.0,
        )

        areas = {"education": 1000, "medical": 500, "sport": 300}
        coeffs = {"education": 1.0, "medical": 0.5, "sport": 0.2}

        new_areas = optimizer._iterate_step(areas, coeffs)

        # S_i^(k+1) = S_i^(k) + ΔS × K_i
        assert new_areas["education"] == pytest.approx(1000 + 100 * 1.0)  # 1100
        assert new_areas["medical"] == pytest.approx(500 + 100 * 0.5)     # 550
        assert new_areas["sport"] == pytest.approx(300 + 100 * 0.2)       # 320

    def test_iterate_step_with_different_delta_s(self) -> None:
        """Итеративный шаг работает с разными ΔS."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            delta_s=50.0,  # Меньший шаг
        )

        areas = {"education": 1000}
        coeffs = {"education": 1.0}

        new_areas = optimizer._iterate_step(areas, coeffs)

        # При ΔS=50: S = 1000 + 50*1 = 1050
        assert new_areas["education"] == pytest.approx(1050)


class TestConstraints:
    """Тесты ограничений."""

    def test_check_constraints_valid(self) -> None:
        """Формула 2.22: Σ S_i ≤ S_участка × α (допустимо)."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,
            population=5000,
            land_use_coeff=0.7,  # 70% = 70 000 м²
        )

        # Допустимо: 65 000 м² < 70 000 м²
        areas = {
            "education": 30000,
            "medical": 20000,
            "sport": 15000,
        }

        assert optimizer._check_constraints(areas) == True

    def test_check_constraints_invalid(self) -> None:
        """Формула 2.22: Σ S_i ≤ S_участка × α (недопустимо)."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,
            population=5000,
            land_use_coeff=0.7,  # 70% = 70 000 м²
        )

        # Недопустимо: 80 000 м² > 70 000 м²
        areas = {
            "education": 40000,
            "medical": 30000,
            "sport": 15000,
        }

        assert optimizer._check_constraints(areas) == False

    def test_check_constraints_at_limit(self) -> None:
        """Ограничение точно на пределе."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,
            population=5000,
            land_use_coeff=0.7,  # 70 000 м²
        )

        # Точно на пределе: 70 000 м² = 70 000 м²
        areas = {
            "education": 30000,
            "medical": 25000,
            "sport": 15000,
        }

        assert optimizer._check_constraints(areas) == True


class TestConvergence:
    """Тесты сходимости."""

    def test_check_convergence_true(self) -> None:
        """Формула 2.23: |F_соц^(k+1) - F_соц^(k)| < ε (сходимость достигнута)."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            convergence_threshold=0.001,
        )

        # Разница < порога
        f_prev = 0.500
        f_curr = 0.5005  # diff = 0.0005 < 0.001

        assert optimizer._check_convergence(f_prev, f_curr) == True

    def test_check_convergence_false(self) -> None:
        """Формула 2.23: |F_соц^(k+1) - F_соц^(k)| < ε (сходимость не достигнута)."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            convergence_threshold=0.001,
        )

        # Разница > порога
        f_prev = 0.500
        f_curr = 0.520  # diff = 0.020 > 0.001

        assert optimizer._check_convergence(f_prev, f_curr) == False

    def test_check_convergence_exact_threshold(self) -> None:
        """Граничный случай: разница ровно на пороге."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            convergence_threshold=0.001,
        )

        # Разница точно равна порогу (не меньше)
        f_prev = 0.500
        f_curr = 0.501  # diff = 0.001 (не < 0.001)

        assert optimizer._check_convergence(f_prev, f_curr) == False


class TestOptimizeMain:
    """Тесты основного алгоритма оптимизации."""

    def test_optimize_returns_result(self) -> None:
        """optimize() возвращает BalanceOptimizerResult."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        result = optimizer.optimize()

        assert isinstance(result, BalanceOptimizerResult)
        assert isinstance(result.base_scenario, Scenario)
        assert isinstance(result.optimized_scenario, Scenario)

    def test_optimize_has_both_scenarios(self) -> None:
        """Результат содержит базовый и оптимизированный сценарии."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        result = optimizer.optimize()

        assert result.base_scenario.name == "Базовый"
        assert result.optimized_scenario.name == "Оптимизированный"
        assert result.base_scenario.f_social > 0
        assert result.optimized_scenario.f_social > 0

    def test_optimize_tracks_iterations(self) -> None:
        """История итераций сохраняется."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            max_iterations=50,
        )

        result = optimizer.optimize()

        assert len(result.iterations) > 0
        assert result.total_iterations > 0
        assert result.iterations[0].iteration == 0

    def test_optimize_calculates_improvement(self) -> None:
        """Метрики улучшения рассчитываются."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        result = optimizer.optimize()

        # Улучшение = opt - base
        expected_abs = result.optimized_scenario.f_social - result.base_scenario.f_social
        assert result.f_social_improvement_abs == pytest.approx(expected_abs)

        # Улучшение в %
        if result.base_scenario.f_social > 0:
            expected_pct = expected_abs / result.base_scenario.f_social * 100
            assert result.f_social_improvement_percent == pytest.approx(expected_pct)

    def test_optimize_respects_constraints(self) -> None:
        """Оптимизация соблюдает ограничения."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,
            population=5000,
            land_use_coeff=0.7,  # 70% = 70 000 м²
        )

        result = optimizer.optimize()

        # Проверить все итерации
        land_area_m2 = 10.0 * 10_000
        max_allowed = land_area_m2 * 0.7

        for iteration in result.iterations:
            assert iteration.total_area_used <= max_allowed

        # И финальный сценарий
        assert result.optimized_scenario.total_area_used <= max_allowed

    def test_optimize_convergence_flag(self) -> None:
        """Флаг сходимости устанавливается корректно."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            convergence_threshold=0.001,
            max_iterations=100,
        )

        result = optimizer.optimize()

        # Флаг должен быть либо True, либо False
        assert isinstance(result.convergence_achieved, bool)
        # Если итераций < max, скорее всего достигнута сходимость
        if result.total_iterations < 100:
            assert result.convergence_achieved == True

    def test_optimize_ranks_and_priorities_saved(self) -> None:
        """Ранги и коэффициенты приоритета сохраняются в результате."""
        optimizer = BalanceOptimizer(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
        )

        result = optimizer.optimize()

        assert len(result.ranks) == 5
        assert len(result.priority_coefficients) == 5

        # Проверить значения
        assert result.ranks["education"] == 1
        assert result.priority_coefficients["education"] == pytest.approx(1.0)
        assert result.priority_coefficients["sport"] == pytest.approx(0.2)


class TestScenarioDataclass:
    """Тесты dataclass Scenario."""

    def test_scenario_creation(self) -> None:
        """Scenario создается с необходимыми полями."""
        scenario = Scenario(
            name="Тест",
            education_area=1000,
            medical_area=500,
            sport_area=300,
            retail_area=200,
            jobs_area=400,
        )

        assert scenario.name == "Тест"
        assert scenario.education_area == 1000
        assert scenario.f_social == 0.0  # default


class TestIterationStepDataclass:
    """Тесты dataclass IterationStep."""

    def test_iteration_step_creation(self) -> None:
        """IterationStep создается корректно."""
        step = IterationStep(
            iteration=0,
            areas={"education": 1000, "medical": 500},
            f_social=0.426,
            total_area_used=1500,
            constraint_satisfied=True,
            improvement=0.05,
        )

        assert step.iteration == 0
        assert step.f_social == 0.426
        assert step.improvement == 0.05

