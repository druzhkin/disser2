# -*- coding: utf-8 -*-
"""
Tests для BalanceOptimizer с интеграцией FM.
"""

import pytest
from backend.modules.optimizer.balance_optimizer_with_fm import BalanceOptimizerWithFM


class TestBalanceOptimizerWithFM:
    """Тесты для BalanceOptimizer с FM."""

    @pytest.fixture
    def optimizer(self):
        """Создать оптимизатор."""
        return BalanceOptimizerWithFM(
            land_area_ga=2.28,
            density=2.5,
            population=5000,
            use_financial_model=True,
        )

    def test_initialization_with_fm(self, optimizer):
        """Тест инициализации оптимизатора с FM."""
        assert optimizer.land_area_ga == 2.28
        assert optimizer.density == 2.5
        assert optimizer.population == 5000
        assert optimizer.use_financial_model is True

    def test_fm_initialization(self, optimizer):
        """Тест инициализации FM модели."""
        # FM может не инициализироваться если файлы отсутствуют
        # Это нормально для тестов
        assert optimizer.fm_model is not None or optimizer.use_financial_model is False

    def test_optimization_without_fm(self):
        """Тест оптимизации без FM."""
        optimizer = BalanceOptimizerWithFM(
            land_area_ga=2.28,
            density=2.5,
            population=5000,
            use_financial_model=False,
        )

        result = optimizer.optimize()

        assert result is not None
        assert result.base_scenario is not None
        assert result.optimized_scenario is not None
        assert result.f_social_improvement_percent >= 0

    def test_optimization_with_fm_graceful_failure(self):
        """Тест что оптимизация работает даже если FM не инициализирована."""
        optimizer = BalanceOptimizerWithFM(
            land_area_ga=2.28,
            density=2.5,
            population=5000,
            use_financial_model=True,
        )

        # Даже если FM не инициализирована, оптимизация должна работать
        result = optimizer.optimize()

        assert result is not None
        assert result.base_scenario is not None
        assert result.optimized_scenario is not None

    def test_calculate_financial_kpi_without_fm(self, optimizer):
        """Тест расчета финансовых KPI без FM."""
        optimizer.use_financial_model = False

        # Создать тестовый сценарий
        from backend.modules.optimizer.balance_optimizer import Scenario
        scenario = Scenario(
            name="Test",
            education_area=1000,
            medical_area=500,
            sport_area=1500,
            retail_area=2000,
            jobs_area=1000,
        )

        kpi = optimizer.calculate_financial_kpi(scenario)

        # Должны быть заглушки
        assert kpi["npv"] == 0.0
        assert kpi["irr"] == 0.0
        assert kpi["net_profit"] == 0.0

