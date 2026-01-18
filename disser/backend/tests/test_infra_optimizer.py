"""Unit-тесты для оптимизатора инфраструктуры."""

import pytest
from app.finance.infra_optimizer import optimize_infrastructure


class TestInfraOptimizer:
    """Тесты функции optimize_infrastructure."""

    def test_basic_optimization(self):
        """Базовый тест оптимизации."""
        base_areas = {
            "school": 10000,
            "kindergarten": 5000,
            "clinic": 3000
        }
        ranks = {
            "school": 1,
            "kindergarten": 2,
            "clinic": 3
        }
        weights = {
            "school": 0.4,
            "kindergarten": 0.4,
            "clinic": 0.2
        }

        result = optimize_infrastructure(base_areas, ranks, weights, irr_floor=0.12)

        # Проверяем структуру результата
        assert "areas_new" in result
        assert "irr" in result
        assert "npv" in result
        assert "n" in result
        assert "f_soc" in result

        # Новые площади должны быть >= базовых
        for infra_type in base_areas.keys():
            assert result["areas_new"][infra_type] >= base_areas[infra_type]

    def test_irr_floor_reached(self):
        """Тест достижения порога IRR."""
        base_areas = {
            "school": 5000,
            "kindergarten": 3000
        }
        ranks = {"school": 1, "kindergarten": 2}
        weights = {"school": 0.6, "kindergarten": 0.4}

        result = optimize_infrastructure(base_areas, ranks, weights, irr_floor=0.12)

        # IRR должен быть >= порога или отмечено как не достигнутый
        if "note" not in result:
            assert result["irr"] >= 0.12

    def test_social_function_calculation(self):
        """Тест расчета социальной функции."""
        base_areas = {
            "school": 10000,
            "clinic": 5000
        }
        ranks = {"school": 1, "clinic": 2}
        weights = {"school": 0.7, "clinic": 0.3}

        result = optimize_infrastructure(base_areas, ranks, weights)

        # Социальная функция должна быть положительной
        assert result["f_soc"] > 0

        # Проверка расчета f_soc
        expected_f_soc = (
            weights["school"] * result["areas_new"]["school"] +
            weights["clinic"] * result["areas_new"]["clinic"]
        )
        assert abs(result["f_soc"] - expected_f_soc) < 0.001

    def test_rank_influence(self):
        """Тест влияния рангов на оптимизацию."""
        base_areas = {
            "school": 10000,
            "kindergarten": 10000
        }

        # Высокий ранг = меньшее увеличение
        ranks_high = {"school": 1, "kindergarten": 3}
        ranks_low = {"school": 3, "kindergarten": 1}

        weights = {"school": 0.5, "kindergarten": 0.5}

        result_high = optimize_infrastructure(base_areas, ranks_high, weights)
        result_low = optimize_infrastructure(base_areas, ranks_low, weights)

        # При более высоком ранге увеличение должно быть меньше
        increase_high = result_high["areas_new"]["kindergarten"] - base_areas["kindergarten"]
        increase_low = result_low["areas_new"]["kindergarten"] - base_areas["kindergarten"]

        assert increase_high <= increase_low

    def test_irr_floor_achievement(self):
        """Тест достижения порога IRR."""
        base_areas = {
            "school": 5000,
            "kindergarten": 3000,
            "clinic": 2000
        }
        ranks = {"school": 1, "kindergarten": 2, "clinic": 3}
        weights = {"school": 0.4, "kindergarten": 0.4, "clinic": 0.2}

        result = optimize_infrastructure(base_areas, ranks, weights, irr_floor=0.12)

        # IRR должен быть >= порога или отмечено как не достигнутое
        if "note" not in result:
            assert result["irr"] >= 0.12, f"IRR {result['irr']} ниже порога 12%"
        else:
            assert result["note"] == "irr_floor_not_reached"

    def test_areas_changes(self):
        """Тест изменения площадей после оптимизации."""
        base_areas = {
            "school": 10000,
            "kindergarten": 5000,
            "clinic": 3000
        }
        ranks = {"school": 1, "kindergarten": 2, "clinic": 3}
        weights = {"school": 0.4, "kindergarten": 0.4, "clinic": 0.2}

        result = optimize_infrastructure(base_areas, ranks, weights)

        # Хотя бы одна площадь должна измениться
        areas_changed = any(
            result["areas_new"][infra] != base_areas[infra]
            for infra in base_areas.keys()
        )
        assert areas_changed, "Хотя бы одна площадь должна измениться после оптимизации"

        # Новые площади должны быть >= базовых
        for infra_type in base_areas.keys():
            assert result["areas_new"][infra_type] >= base_areas[infra_type], \
                f"Площадь {infra_type} уменьшилась: {result['areas_new'][infra_type]} < {base_areas[infra_type]}"

    def test_social_function_calculation(self):
        """Тест корректности расчета социальной функции."""
        base_areas = {
            "school": 10000,
            "kindergarten": 5000
        }
        ranks = {"school": 1, "kindergarten": 2}
        weights = {"school": 0.6, "kindergarten": 0.4}

        result = optimize_infrastructure(base_areas, ranks, weights)

        # Социальная функция должна быть рассчитана корректно
        expected_f_soc = (
            weights["school"] * result["areas_new"]["school"] +
            weights["kindergarten"] * result["areas_new"]["kindergarten"]
        )

        assert abs(result["f_soc"] - expected_f_soc) < 0.001, \
            f"Социальная функция рассчитана неверно: {result['f_soc']} != {expected_f_soc}"

    def test_optimization_iterations(self):
        """Тест количества итераций оптимизации."""
        base_areas = {"school": 10000, "clinic": 5000}
        ranks = {"school": 1, "clinic": 2}
        weights = {"school": 0.5, "clinic": 0.5}

        result = optimize_infrastructure(base_areas, ranks, weights, N_max=5)

        # Количество итераций должно быть в допустимых пределах
        assert 0 <= result["n"] <= 5, f"Количество итераций {result['n']} вне диапазона [0, 5]"
