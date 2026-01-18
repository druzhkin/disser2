"""Тесты расчета весов для F_соц из МАИ."""

import pytest
from backend.modules.social.ahp_weights import AHPWeightsCalculator
from backend.modules.ahp.calculator import AHP_Calculator
from backend.models.ahp import AHPWeights


class TestAHPWeightsCalculator:
    """Тесты расчета весов из МАИ."""

    def test_calculate_weights_from_ahp(self) -> None:
        """Веса рассчитываются из результатов МАИ."""
        # Подготовка: расчет МАИ
        ahp_calc = AHP_Calculator()
        ahp_weights = AHPWeights(
            accessibility=0.2,
            ecology=0.2,
            transport=0.2,
            socialInfra=0.3,  # Социальная инфраструктура важна
            economics=0.1
        )
        ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

        # Расчет весов для F_соц
        weights_calc = AHPWeightsCalculator()
        weights = weights_calc.calculate_weights(ahp_result)

        # Проверки
        assert len(weights) == 5
        assert "education" in weights
        assert "medical" in weights
        assert "sport" in weights
        assert "retail_msp" in weights
        assert "jobs" in weights

        # Сумма = 1
        assert sum(weights.values()) == pytest.approx(1.0, abs=0.01)

        # Все веса > 0
        assert all(w > 0 for w in weights.values())

    def test_distance_formula(self) -> None:
        """Формула w = distance^-1 × object_weight работает."""
        weights_calc = AHPWeightsCalculator()

        # Проверка коэффициентов удаленности
        assert weights_calc.DISTANCE_WEIGHTS["education"] == 5
        assert weights_calc.DISTANCE_WEIGHTS["medical"] == 10
        assert weights_calc.DISTANCE_WEIGHTS["sport"] == 15
        assert weights_calc.DISTANCE_WEIGHTS["retail_msp"] == 10
        assert weights_calc.DISTANCE_WEIGHTS["jobs"] == 15

    def test_normalization(self) -> None:
        """Веса нормализуются (сумма = 1)."""
        ahp_calc = AHP_Calculator()
        ahp_weights = AHPWeights(
            accessibility=0.5,
            ecology=0.1,
            transport=0.1,
            socialInfra=0.2,
            economics=0.1
        )
        ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

        weights_calc = AHPWeightsCalculator()
        weights = weights_calc.calculate_weights(ahp_result)

        # Сумма весов = 1
        assert sum(weights.values()) == pytest.approx(1.0, abs=0.001)

    def test_default_weights(self) -> None:
        """Веса по умолчанию корректны."""
        weights_calc = AHPWeightsCalculator()
        weights = weights_calc.get_default_weights()

        assert len(weights) == 5
        assert sum(weights.values()) == pytest.approx(1.0, abs=0.01)

        # Проверка значений
        assert weights["education"] == 0.25
        assert weights["medical"] == 0.15
        assert weights["sport"] == 0.15

    def test_zero_ahp_weights(self) -> None:
        """При нулевых весах МАИ возвращаются равномерные веса."""
        ahp_calc = AHP_Calculator()
        ahp_weights = AHPWeights(
            accessibility=0.0,
            ecology=0.0,
            transport=0.0,
            socialInfra=0.0,
            economics=0.0
        )
        ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

        weights_calc = AHPWeightsCalculator()
        weights = weights_calc.calculate_weights(ahp_result)

        # Равномерное распределение
        assert all(w == pytest.approx(0.2, abs=0.01) for w in weights.values())

    def test_extract_object_weights(self) -> None:
        """Извлечение весов объектов из МАИ работает."""
        ahp_calc = AHP_Calculator()
        ahp_weights = AHPWeights(
            accessibility=0.2,
            ecology=0.2,
            transport=0.2,
            socialInfra=0.4,  # Высокий вес
            economics=0.0     # Низкий вес
        )
        ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

        weights_calc = AHPWeightsCalculator()
        object_weights = weights_calc._extract_object_weights(ahp_result)

        # Социальная инфраструктура имеет больший вес
        assert object_weights["education"] > object_weights["jobs"]
        assert object_weights["medical"] > object_weights["retail_msp"]


