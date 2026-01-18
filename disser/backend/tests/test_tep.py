"""Тесты модуля расчета ТЭП."""

import pytest
from backend.modules.tep import (
    TepCalculator,
    TepInput,
    TepResult,
)
from backend.core.errors import ValidationError


class TestTepInput:
    """Тесты валидации входных данных."""

    def test_valid_input(self) -> None:
        """Валидные данные проходят проверку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=2.5,
            population=5000,
            non_residential_ratio=0.15
        )
        input_data.validate()  # Не должно быть ошибок

    def test_invalid_land_area(self) -> None:
        """Отрицательная площадь вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=-1,
            density=2.5,
            population=5000
        )
        with pytest.raises(ValidationError):
            input_data.validate()

    def test_invalid_density(self) -> None:
        """Плотность вне диапазона вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=0.5,  # < 1.0
            population=5000
        )
        with pytest.raises(ValidationError):
            input_data.validate()

    def test_invalid_non_residential_ratio(self) -> None:
        """Доля нежилой > 0.5 вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=2.5,
            population=5000,
            non_residential_ratio=0.6  # > 0.5
        )
        with pytest.raises(ValidationError):
            input_data.validate()


class TestTepCalculator:
    """Тесты расчета ТЭП."""

    def test_calculate_areas(self) -> None:
        """Расчет площадей работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,        # → 200 000 м² застройки
            population=5000,
            non_residential_ratio=0.2  # 20% нежилой
        )

        result = calc.calculate(input_data)

        # Проверки
        assert result.areas.total_built == 200_000
        assert result.areas.residential > 0
        assert result.areas.retail > 0

    def test_calculate_jobs(self) -> None:
        """Расчет рабочих мест работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            non_residential_ratio=0.2
        )

        result = calc.calculate(input_data)

        assert result.jobs.total > 0
        assert result.jobs.retail > 0
        assert result.jobs.commercial > 0
        assert result.jobs.retail_msp_count > 0
        assert result.jobs.total == result.jobs.retail + result.jobs.commercial

    def test_calculate_social_infra(self) -> None:
        """Расчет социальной инфраструктуры работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)

        # На 5000 жителей должно быть:
        # Школьные места: 5000 / 1000 * 125 = 625
        assert result.social_infra.school_places == 625

        # Места в садах: 5000 / 1000 * 75 = 375
        assert result.social_infra.kindergarten_places == 375

        # Спорт: 5000 * 0.2 = 1000 м²
        assert result.social_infra.sport_area == 1000

        # Медицина: 5000 * 0.15 = 750 м²
        assert result.social_infra.medical_area == 750

        # Благоустройство: 100 000 м² * 0.25 = 25 000 м²
        assert result.social_infra.green_area == 25_000

    def test_custom_norms(self) -> None:
        """Пользовательские нормативы применяются корректно."""
        custom_norms = TepCalculator._get_default_norms()
        custom_norms["school_places_per_1000"] = 150  # Увеличить норматив

        calc = TepCalculator(norms=custom_norms)
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)

        # Школьные места: 5000 / 1000 * 150 = 750
        assert result.social_infra.school_places == 750

    def test_to_dict(self) -> None:
        """Преобразование в словарь работает."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)
        result_dict = result.to_dict()

        assert "input" in result_dict
        assert "areas" in result_dict
        assert "jobs" in result_dict
        assert "social_infra" in result_dict
        assert result_dict["input"]["land_area_ga"] == 10.0

    def test_zero_population(self) -> None:
        """При нулевом населении социальная инфраструктура = 0."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=0
        )

        result = calc.calculate(input_data)

        assert result.social_infra.school_places == 0
        assert result.social_infra.kindergarten_places == 0
        assert result.social_infra.sport_area == 0
        assert result.social_infra.medical_area == 0

    def test_minimum_density(self) -> None:
        """Минимальная плотность 1.0 работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=1.0,  # Минимум
            population=2000
        )

        result = calc.calculate(input_data)

        assert result.areas.total_built == 100_000  # 10 га × 1.0

    def test_calculate_retail_msp_count(self) -> None:
        """Расчет количества МСП ритейл работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            non_residential_ratio=0.2  # 20% нежилой
        )

        result = calc.calculate(input_data)

        # Проверки
        assert result.jobs.retail_msp_count > 0

        # Формула: retail_area / 50
        expected_msp = int(result.areas.retail / 50)
        assert result.jobs.retail_msp_count == expected_msp

    def test_retail_msp_zero_retail_area(self) -> None:
        """При нулевой площади ретейла МСП = 0."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=1.0,
            population=1000,
            non_residential_ratio=0.0  # Нет нежилой застройки
        )

        result = calc.calculate(input_data)

        # Нет ретейла → нет МСП
        assert result.areas.retail == 0
        assert result.jobs.retail_msp_count == 0


