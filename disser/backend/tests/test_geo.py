"""Unit-тесты для гео-модуля."""

import pytest
from app.geo.analyzer import haversine_m, find_objects_within_radius, deficit_score


class TestHaversine:
    """Тесты функции haversine_m."""

    def test_moscow_to_moscow(self):
        """Расстояние Москва-Москва должно быть близко к 0."""
        distance = haversine_m(55.7558, 37.6173, 55.7558, 37.6173)
        assert distance < 1  # менее 1 метра

    def test_moscow_to_spb(self):
        """Расстояние Москва-СПб должно быть около 635 км."""
        distance = haversine_m(55.7558, 37.6173, 59.9343, 30.3351)
        # 635 км ± 5 км (допуск на неточность формулы)
        assert 630000 <= distance <= 640000


class TestFindObjects:
    """Тесты функции find_objects_within_radius."""

    def test_find_in_moscow(self):
        """Поиск объектов в радиусе 2 км от центра Москвы."""
        objects = find_objects_within_radius(55.7558, 37.6173, 2000, ["school", "clinic"])
        assert len(objects) > 0
        assert all(obj["distance_m"] <= 2000 for obj in objects)
        assert all(obj["type"] in ["school", "clinic"] for obj in objects)


class TestDeficitScore:
    """Тесты функции deficit_score."""

    def test_normal_deficits(self):
        """Расчет дефицитов для нормальных расстояний."""
        # Пример объектов с разными расстояниями
        objects = [
            {"type": "school", "distance_m": 500},  # 0.5 км
            {"type": "clinic", "distance_m": 1500},  # 1.5 км
        ]

        deficits = deficit_score(objects)

        # Должны быть рассчитаны дефициты для всех типов
        assert "school" in deficits
        assert "clinic" in deficits
        assert all(0 <= deficit <= 1 for deficit in deficits.values())

    def test_zero_deficit(self):
        """Нулевой дефицит при близком расположении."""
        objects = [
            {"type": "school", "distance_m": 100},  # Очень близко
        ]

        deficits = deficit_score(objects)
        assert deficits["school"] < 0.1  # Почти нулевой дефицит

    def test_high_deficit(self):
        """Высокий дефицит при дальнем расположении."""
        objects = [
            {"type": "school", "distance_m": 5000},  # Далеко
        ]

        deficits = deficit_score(objects)
        assert deficits["school"] > 0.8  # Высокий дефицит
