"""Unit-тесты для модуля AHP."""

import pytest
from app.analysis.ahp import normalize_weights, site_score
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader


class TestNormalizeWeights:
    """Тесты функции normalize_weights."""

    def test_normalize_equal_weights(self):
        """Нормализация равных весов."""
        weights = {"a": 1, "b": 1, "c": 1}
        normalized = normalize_weights(weights)
        expected = 1/3
        assert all(abs(v - expected) < 0.001 for v in normalized.values())

    def test_normalize_sum_to_one(self):
        """Сумма нормализованных весов должна быть 1."""
        weights = {"loc": 0.4, "attr": 0.4, "norm": 0.2}
        normalized = normalize_weights(weights)
        total = sum(normalized.values())
        assert abs(total - 1.0) < 0.001

    def test_normalize_zero_weights(self):
        """Обработка нулевых весов."""
        weights = {"a": 0, "b": 0, "c": 1}
        normalized = normalize_weights(weights)
        assert normalized["a"] == normalized["b"] == 1/3
        assert normalized["c"] == 1/3


class TestSiteScore:
    """Тесты функции site_score."""

    def test_perfect_site(self):
        """Идеальный участок (все оценки = 1)."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}
        score = site_score(1.0, 1.0, 1.0, weights)
        assert abs(score - 1.0) < 0.001

    def test_poor_site(self):
        """Плохой участок (все оценки = 0)."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}
        score = site_score(0.0, 0.0, 0.0, weights)
        assert abs(score - 0.0) < 0.001

    def test_weighted_score(self):
        """Проверка взвешенного расчета."""
        weights = {"loc": 0.5, "attr": 0.3, "norm": 0.2}
        score = site_score(1.0, 0.5, 0.0, weights)
        expected = 0.5 * 1.0 + 0.3 * 0.5 + 0.2 * 0.0
        assert abs(score - expected) < 0.001

    def test_score_bounds(self):
        """Проверка границ оценки."""
        weights = {"loc": 1/3, "attr": 1/3, "norm": 1/3}

        # Все оценки должны быть в пределах [0, 1]
        for loc in [0.0, 0.5, 1.0]:
            for attr in [0.0, 0.5, 1.0]:
                for norm in [0.0, 0.5, 1.0]:
                    score = site_score(loc, attr, norm, weights)
                    assert 0.0 <= score <= 1.0


class TestAHPOntology:
    """Тесты загрузчика OWL-онтологии МАИ."""
    
    def test_neo4j_loader_initialization(self):
        """Инициализация мок-загрузчика Neo4j."""
        loader = Neo4jOntologyLoader(mock=True)
        assert loader is not None
        assert loader.mock is True
    
    def test_ahp_hierarchy_loaded(self):
        """Проверка успешной загрузки иерархии."""
        loader = Neo4jOntologyLoader(mock=True)
        result = loader.load_ahp_hierarchy()
        assert result is True
    
    def test_get_criteria_by_category_financial(self):
        """Получение финансовых критериев."""
        loader = Neo4jOntologyLoader(mock=True)
        criteria = loader.get_criteria_by_category("Financial")
        assert isinstance(criteria, list)
        assert len(criteria) > 0
        assert "NPV" in criteria
        assert "IRR" in criteria
    
    def test_get_criteria_by_category_infrastructure(self):
        """Получение критериев инфраструктуры."""
        loader = Neo4jOntologyLoader(mock=True)
        criteria = loader.get_criteria_by_category("Infrastructure")
        assert isinstance(criteria, list)
        assert "School_coverage" in criteria
        assert "Clinic_coverage" in criteria
    
    def test_get_criteria_by_category_social(self):
        """Получение социальных критериев."""
        loader = Neo4jOntologyLoader(mock=True)
        criteria = loader.get_criteria_by_category("Social")
        assert isinstance(criteria, list)
        assert "Employment" in criteria
        assert "Community" in criteria
    
    def test_get_criteria_by_category_environmental(self):
        """Получение экологических критериев."""
        loader = Neo4jOntologyLoader(mock=True)
        criteria = loader.get_criteria_by_category("Environmental")
        assert isinstance(criteria, list)
        assert "Green_area_ratio" in criteria
    
    def test_get_all_criteria(self):
        """Получение всех критериев по категориям."""
        loader = Neo4jOntologyLoader(mock=True)
        all_criteria = loader.get_all_criteria()
        assert isinstance(all_criteria, dict)
        assert "Financial" in all_criteria
        assert "Infrastructure" in all_criteria
        assert "Social" in all_criteria
        assert "Environmental" in all_criteria
    
    def test_category_weights(self):
        """Проверка весов категорий."""
        loader = Neo4jOntologyLoader(mock=True)
        weight = loader.get_category_weight("Financial")
        assert weight == 0.25
        
        # Все категории должны иметь одинаковый вес (0.25)
        for category in ["Financial", "Infrastructure", "Social", "Environmental"]:
            assert loader.get_category_weight(category) == 0.25
    
    def test_unknown_category(self):
        """Обработка неизвестной категории."""
        loader = Neo4jOntologyLoader(mock=True)
        criteria = loader.get_criteria_by_category("Unknown")
        assert criteria == []
    
    def test_loader_context_manager(self):
        """Тестирование context manager для загрузчика."""
        with Neo4jOntologyLoader(mock=True) as loader:
            assert loader is not None
            criteria = loader.get_criteria_by_category("Financial")
            assert len(criteria) > 0
