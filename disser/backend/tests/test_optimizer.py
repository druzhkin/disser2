"""Юнит-тесты оптимизатора проекта."""

import numpy as np
import pytest

from app.finance.schema import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
from backend.core.optimization_config import (
    InfrastructureDistribution,
    OptimizationBounds,
    SocialEffectWeights,
)
from backend.modules.optimizer.constraints import FinancialConstraint
from backend.modules.optimizer.exceptions import OptimizationError
from backend.modules.optimizer.model_runner import run_model
from backend.modules.optimizer.optimizer import ProjectOptimizer
from backend.modules.optimizer.social_effect import SocialEffectCalculator
from backend.modules.optimizer.validation import validate_optimization_input


@pytest.fixture()
def sample_request() -> CalcRequest:
    return CalcRequest(
        site=Site(
            name="Test",
            address="Test Address",
            cad_number="77:04:0003006:5823",
            ownership="собственность",
            area_ga=8.4,
            density_m2_per_ga=30000,
        ),
        mix=Mix(
            residential_share=0.7,
            commercial_share=0.2,
            social_share=0.1,
            sellable_ratio_res=1.0,
            sellable_ratio_com=0.8,
            parking_count=0,
            parking_price=0,
        ),
        price=Price(
            residential_per_m2=350000,
            commercial_per_m2=400000,
            other_items=[],
        ),
        cost=Cost(
            residential_per_m2=160000,
            commercial_per_m2=140000,
            infra_lump_sum=500000000,
            land_lump_sum=200000000,
            soft_cost_pct_of_hard=0.05,
            opex_pct_of_revenue=0.02,
            opex_fixed_per_period=0,
        ),
        calendar=Calendar(
            periodicity="quarter",
            horizon_periods=20,
            sales_profile="s_curve",
            capex_profile="frontloaded",
            collections_lag_periods=1,
            costs_start_period=1,
            sales_start_period=5,
        ),
        finance=Finance(
            discount_rate=0.12,
            include_tax=False,
            tax_profit_pct=0.0,
        ),
    )


def test_social_effect_calculation(sample_request):
    calc = SocialEffectCalculator(
        weights=SocialEffectWeights(),
        distribution=InfrastructureDistribution(),
    )
    x = np.array([0.8, 0.4, 1.0, 0.9, 1.0, 1.0])
    result = calc.calculate(x, sample_request.site.area_ga)
    assert result > 0


def test_financial_constraint_valid(sample_request):
    constraint = FinancialConstraint()
    x = np.array([0.8, 0.4, 1.0, 0.9, 1.0, 1.0])
    value = constraint.check(x, sample_request)
    assert isinstance(value, float)


def test_project_optimizer_success(sample_request):
    optimizer = ProjectOptimizer(
        social_calc=SocialEffectCalculator(
            weights=SocialEffectWeights(),
            distribution=InfrastructureDistribution(),
        ),
        constraint=FinancialConstraint(run_model_fn=run_model),
        bounds=OptimizationBounds(),
    )
    result = optimizer.optimize(sample_request)
    assert result["optimization_status"] == "success"
    assert "results" in result
    assert "kpi" in result["results"]


def test_validate_input_invalid_area(sample_request):
    bad_request = sample_request.model_copy(deep=True)
    bad_request.site.area_ga = 0
    with pytest.raises(OptimizationError):
        validate_optimization_input(bad_request)


