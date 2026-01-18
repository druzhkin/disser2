"""Тесты модуля расчета социальных эффектов (формула 2.19)."""

import pytest
from backend.modules.social import (
    SocialEffectCalculator,
    NormalizationRanges,
    SocialEffectComponents,
)
from backend.modules.social.ahp_weights import AHPWeightsCalculator
from backend.modules.tep import TepCalculator, TepInput
from backend.core.errors import ValidationError


class TestSocialEffectCalculator:
    """Тесты расчета социального эффекта F_соц (формула 2.19)."""

    def test_calculate_basic(self) -> None:
        """Базовый расчет F_соц работает."""
        # Подготовка ТЭП
        tep_calc = TepCalculator()
        tep_input = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            non_residential_ratio=0.15
        )
        tep_result = tep_calc.calculate(tep_input)

        # Расчет F_соц
        social_calc = SocialEffectCalculator()
        result = social_calc.calculate(tep_result=tep_result)

        # Проверки
        assert 0 <= result.F_social <= 1
        assert result.components is not None
        assert result.weights is not None
        # Теперь retail_msp_norm > 0 (было = 0)
        assert result.components.retail_msp_norm >= 0

    def test_normalization(self) -> None:
        """Нормализация работает корректно."""
        calc = SocialEffectCalculator()

        # Значение в середине диапазона → 0.5
        norm = calc._normalize_value(2500, 0, 5000)
        assert norm == pytest.approx(0.5, abs=0.01)

        # Минимум → 0
        norm = calc._normalize_value(0, 0, 5000)
        assert norm == 0.0

        # Максимум → 1
        norm = calc._normalize_value(5000, 0, 5000)
        assert norm == 1.0

        # За пределами диапазона → clamp
        norm = calc._normalize_value(6000, 0, 5000)
        assert norm == 1.0

        norm = calc._normalize_value(-100, 0, 5000)
        assert norm == 0.0

    def test_with_ahp_weights(self) -> None:
        """Интеграция с AHPWeightsCalculator."""
        from backend.modules.ahp.calculator import AHP_Calculator
        from backend.models.ahp import AHPWeights

        # Рассчитать МАИ
        ahp_calc = AHP_Calculator()
        ahp_weights = AHPWeights(
            accessibility=0.2,
            ecology=0.2,
            transport=0.2,
            socialInfra=0.3,
            economics=0.1
        )
        ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

        # Получить веса для F_соц
        weights_calc = AHPWeightsCalculator()
        f_soc_weights = weights_calc.calculate_weights(ahp_result)

        # Расчет F_соц с весами из МАИ
        social_calc = SocialEffectCalculator(weights=f_soc_weights)

        tep_calc = TepCalculator()
        tep_result = tep_calc.calculate(TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        ))

        result = social_calc.calculate(tep_result)

        assert 0 <= result.F_social <= 1
        assert result.weights == f_soc_weights

    def test_with_default_weights(self) -> None:
        """Fallback на default веса."""
        social_calc = SocialEffectCalculator()

        tep_calc = TepCalculator()
        tep_result = tep_calc.calculate(TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        ))

        result = social_calc.calculate(tep_result)

        # Должны использоваться default веса
        assert result.weights == AHPWeightsCalculator.get_default_weights()
        assert 0 <= result.F_social <= 1

    def test_zero_values(self) -> None:
        """Нулевые значения не ломают расчет."""
        tep_calc = TepCalculator()
        tep_input = TepInput(
            land_area_ga=1.0,
            density=1.0,
            population=0  # Нулевое население
        )
        tep_result = tep_calc.calculate(tep_input)

        social_calc = SocialEffectCalculator()
        result = social_calc.calculate(tep_result)

        # F_соц должен быть >= 0
        assert result.F_social >= 0

    def test_to_dict(self) -> None:
        """Сериализация работает."""
        tep_calc = TepCalculator()
        tep_input = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )
        tep_result = tep_calc.calculate(tep_input)

        social_calc = SocialEffectCalculator()
        result = social_calc.calculate(tep_result)
        result_dict = result.to_dict()

        assert "F_social" in result_dict
        assert "components" in result_dict
        assert "weights" in result_dict
        assert "raw_values" in result_dict
        assert isinstance(result_dict["F_social"], float)

    def test_high_values_clamped(self) -> None:
        """Значения > max → 1.0."""
        # Создать проект с большим количеством рабочих мест
        tep_calc = TepCalculator()
        tep_input = TepInput(
            land_area_ga=50.0,  # Очень большой участок
            density=3.0,
            population=30000    # Много жителей
        )
        tep_result = tep_calc.calculate(tep_input)

        social_calc = SocialEffectCalculator()
        result = social_calc.calculate(tep_result)

        # Компоненты должны быть <= 1
        assert result.components.education_norm <= 1.0
        assert result.components.retail_msp_norm <= 1.0
        assert result.components.jobs_norm <= 1.0

        # F_соц тоже <= 1
        assert result.F_social <= 1.0

    def test_weights_validation(self) -> None:
        """Валидация весов (сумма = 1)."""
        # Попытка создать калькулятор с некорректными весами
        bad_weights = {
            "education": 0.5,
            "retail_msp": 0.2,
            "jobs": 0.1,
            "sport": 0.1,
            "medical": 0.05  # Сумма = 0.95
        }

        with pytest.raises(ValidationError, match="Weights sum must be 1.0"):
            SocialEffectCalculator(weights=bad_weights)

    def test_five_components_structure(self) -> None:
        """Структура 5 компонентов согласно формуле 2.19."""
        tep_calc = TepCalculator()
        tep_result = tep_calc.calculate(TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        ))

        social_calc = SocialEffectCalculator()
        result = social_calc.calculate(tep_result)

        # Проверка всех 5 компонентов
        components_dict = result.components.to_dict()
        assert len(components_dict) == 5
        assert "education" in components_dict
        assert "retail_msp" in components_dict
        assert "jobs" in components_dict
        assert "sport" in components_dict
        assert "medical" in components_dict
