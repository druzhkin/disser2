"""Тесты для AHP (метод анализа иерархий) и оценки привлекательности участка."""

import pytest
from app.analysis.ahp import normalize_weights, site_score
from app.analysis.site_eval import evaluate_site


class TestNormalizeWeights:
    """Тесты функции normalize_weights."""

    def test_normalize_equal_weights(self):
        """Нормализация равных весов дает равные значения."""
        weights = {"loc": 1.0, "attr": 1.0, "norm": 1.0}
        normalized = normalize_weights(weights)

        expected = 1/3
        assert all(abs(v - expected) < 0.001 for v in normalized.values())

    def test_normalize_sum_to_one(self):
        """Сумма нормализованных весов всегда равна 1."""
        test_cases = [
            {"loc": 0.4, "attr": 0.4, "norm": 0.2},
            {"loc": 1.0, "attr": 2.0, "norm": 3.0},
            {"loc": 0.1, "attr": 0.1, "norm": 0.8},
        ]

        for weights in test_cases:
            normalized = normalize_weights(weights)
            total = sum(normalized.values())
            assert abs(total - 1.0) < 0.001, f"Сумма весов {total} != 1.0 для {weights}"

    def test_normalize_zero_weights(self):
        """Обработка нулевых весов - равное распределение."""
        weights = {"loc": 0, "attr": 0, "norm": 1}
        normalized = normalize_weights(weights)

        # Нулевые веса должны стать равными
        assert normalized["loc"] == normalized["attr"] == 1/3
        assert normalized["norm"] == 1/3

    def test_normalize_single_weight(self):
        """Один ненулевой вес дает ему значение 1."""
        weights = {"loc": 1.0, "attr": 0, "norm": 0}
        normalized = normalize_weights(weights)

        assert normalized["loc"] == 1.0
        assert normalized["attr"] == 0
        assert normalized["norm"] == 0


class TestSiteScore:
    """Тесты функции site_score."""

    def test_perfect_site_score(self):
        """Идеальный участок дает оценку 1.0."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}
        score = site_score(1.0, 1.0, 1.0, weights)
        assert abs(score - 1.0) < 0.001

    def test_poor_site_score(self):
        """Плохой участок дает оценку 0.0."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}
        score = site_score(0.0, 0.0, 0.0, weights)
        assert abs(score - 0.0) < 0.001

    def test_weighted_score_calculation(self):
        """Корректный расчет взвешенной оценки."""
        weights = {"loc": 0.5, "attr": 0.3, "norm": 0.2}
        score = site_score(1.0, 0.5, 0.0, weights)

        expected = 0.5 * 1.0 + 0.3 * 0.5 + 0.2 * 0.0
        assert abs(score - expected) < 0.001

    def test_score_bounds(self):
        """Оценка всегда в диапазоне [0, 1]."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}

        # Тестируем различные комбинации оценок
        test_cases = [
            (0.0, 0.0, 0.0),
            (0.5, 0.5, 0.5),
            (1.0, 1.0, 1.0),
            (0.2, 0.8, 0.6),
            (1.0, 0.0, 0.5),
        ]

        for loc, attr, norm in test_cases:
            score = site_score(loc, attr, norm, weights)
            assert 0.0 <= score <= 1.0, f"Оценка {score} вне диапазона [0, 1] для ({loc}, {attr}, {norm})"

    def test_score_clamping(self):
        """Входные значения автоматически ограничиваются диапазоном [0, 1]."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}

        # Значения вне диапазона должны быть ограничены
        score = site_score(1.5, -0.2, 0.8, weights)
        assert 0.0 <= score <= 1.0


class TestEvaluateSite:
    """Тесты функции evaluate_site."""

    def test_evaluate_site_return_structure(self):
        """evaluate_site возвращает корректную структуру."""
        result = evaluate_site(55.7558, 37.6173, {"loc": 0.4, "attr": 0.4, "norm": 0.2})

        required_keys = ["deficits", "site_index"]
        for key in required_keys:
            assert key in result, f"Отсутствует ключ {key}"

        # Проверяем структуру дефицитов
        deficits = result["deficits"]
        expected_types = ["school", "kindergarten", "clinic", "park", "metro", "sport", "retail"]
        for infra_type in expected_types:
            assert infra_type in deficits, f"Отсутствует дефицит для {infra_type}"
            assert isinstance(deficits[infra_type], (int, float)), f"Дефицит {infra_type} должен быть числом"
            assert 0.0 <= deficits[infra_type] <= 1.0, f"Дефицит {infra_type} вне диапазона [0, 1]"

    def test_evaluate_site_index_range(self):
        """site_index всегда в диапазоне [0, 1]."""
        # Тестируем разные координаты
        test_coords = [
            (55.7558, 37.6173),  # Москва, центр
            (55.7642, 37.6026),  # Москва, Арбат
            (59.9343, 30.3351),  # СПб
        ]

        weights = {"loc": 0.4, "attr": 0.4, "norm": 0.2}

        for lat, lon in test_coords:
            result = evaluate_site(lat, lon, weights)
            site_index = result["site_index"]
            assert 0.0 <= site_index <= 1.0, f"site_index {site_index} вне диапазона [0, 1] для ({lat}, {lon})"

    def test_evaluate_site_with_different_weights(self):
        """evaluate_site корректно работает с разными весами."""
        coords = (55.7558, 37.6173)

        # Тестируем разные наборы весов
        weight_sets = [
            {"loc": 0.4, "attr": 0.4, "norm": 0.2},
            {"loc": 0.5, "attr": 0.3, "norm": 0.2},
            {"loc": 1/3, "attr": 1/3, "norm": 1/3},
        ]

        for weights in weight_sets:
            result = evaluate_site(coords[0], coords[1], weights)
            assert "site_index" in result
            assert "deficits" in result

    def test_evaluate_site_deficits_calculation(self):
        """Дефициты рассчитываются корректно."""
        # Координаты с хорошей инфраструктурой (центр Москвы)
        result = evaluate_site(55.7558, 37.6173, {"loc": 0.4, "attr": 0.4, "norm": 0.2})

        deficits = result["deficits"]

        # Некоторые дефициты должны быть низкими в центре города
        low_deficit_count = sum(1 for d in deficits.values() if d < 0.5)
        assert low_deficit_count > 0, "Должен быть хотя бы один низкий дефицит в центре города"
