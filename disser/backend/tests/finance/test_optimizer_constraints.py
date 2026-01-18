"""Тесты ограничений квартального оптимизатора."""

import pytest
from backend.modules.finance.optimizer import optimize_project
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_housing_area_constraint():
    """Тест: ΔHousing ≤ 0 (жилплощадь не увеличивается)."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 4,
            'sales_start_q': 3
        },
        sales={
            'area_sqm': 80000,
            'avg_price_per_sqm': 250000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 8000,
            'soft_cost_mln': 800,
            'infra_cost_mln': 1600,
            'land_cost_mln': 800,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 1000, 1000, 0, 0, 0, 0],
            capex_infra_q=[400, 400, 400, 400, 0, 0, 0, 0],
            capex_soft_q=[160, 160, 160, 160, 0, 0, 0, 0],
            opex_q=[200, 200, 300, 300, 300, 300, 300, 300],
            vat_in_q=[100, 100, 100, 100, 50, 50, 50, 50],
            vat_out_q=[50, 50, 150, 150, 150, 150, 150, 150]
        )
    )

    # Convert to dict for optimizer
    inputs_dict = inputs.model_dump()

    # Test optimization
    result = optimize_project(inputs_dict)

    # Check optimization results
    assert 'optimization' in result, "Optimization results should be present"
    opt = result['optimization']

    assert 'housing_area_change_pct' in opt, "Housing change should be tracked"
    assert 'infrastructure_change_pct' in opt, "Infrastructure change should be tracked"
    assert 'constraints_satisfied' in opt, "Constraint satisfaction should be checked"

    # Housing area should not increase (constraint: ΔHousing ≤ 0)
    housing_change = opt['housing_area_change_pct']
    assert housing_change <= 0.001, f"Housing area should not increase: {housing_change:.3%}"

def test_infrastructure_constraint():
    """Тест: ΔInfra ≥ 0 (инфраструктура может расти)."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 6,
            'discount_rate_annual': 0.12,
            'construction_start_q': 1,
            'construction_end_q': 3,
            'sales_start_q': 2
        },
        sales={
            'area_sqm': 60000,
            'avg_price_per_sqm': 200000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 6000,
            'soft_cost_mln': 600,
            'infra_cost_mln': 1200,
            'land_cost_mln': 600,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1500, 1500, 1500, 0, 0, 0],
            capex_infra_q=[300, 300, 300, 0, 0, 0],
            capex_soft_q=[120, 120, 120, 0, 0, 0],
            opex_q=[200, 200, 300, 300, 300, 300],
            vat_in_q=[90, 90, 90, 45, 45, 45],
            vat_out_q=[45, 135, 135, 135, 135, 135]
        )
    )

    inputs_dict = inputs.model_dump()
    result = optimize_project(inputs_dict)

    opt = result['optimization']

    # Infrastructure can increase (constraint: ΔInfra ≥ 0)
    infra_change = opt['infrastructure_change_pct']
    assert infra_change >= -0.001, f"Infrastructure can increase: {infra_change:.3%}"

def test_irr_constraint():
    """Тест: IRR ≥ 12% (целевая доходность)."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 10,
            'discount_rate_annual': 0.08,
            'construction_start_q': 1,
            'construction_end_q': 5,
            'sales_start_q': 3
        },
        sales={
            'area_sqm': 100000,
            'avg_price_per_sqm': 280000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 10000,
            'soft_cost_mln': 1000,
            'infra_cost_mln': 2000,
            'land_cost_mln': 1000,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000]*5 + [0]*5,
            capex_infra_q=[400]*5 + [0]*5,
            capex_soft_q=[160]*5 + [0]*5,
            opex_q=[250]*10,
            vat_in_q=[120]*5 + [60]*5,
            vat_out_q=[60]*2 + [180]*8
        )
    )

    inputs_dict = inputs.model_dump()

    # Test with IRR constraint
    constraints = {'irr_target_annual': 0.12}
    result = optimize_project(inputs_dict, constraints)

    opt = result['optimization']
    baseline_irr = result['kpi']['irr']

    # Check if IRR constraint is evaluated
    assert 'constraints_satisfied' in opt, "IRR constraint should be evaluated"
    assert isinstance(opt['constraints_satisfied'], bool), "Constraint satisfaction should be boolean"

    # If IRR < target, optimization should flag it
    if baseline_irr < 0.12:
        assert not opt['constraints_satisfied'], f"IRR constraint should fail: {baseline_irr:.1%} < 12%"
        assert len(opt['issues']) > 0, "Issues should be reported for failed constraints"

def test_optimization_summary():
    """Тест: оптимизация возвращает корректный summary."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 4,
            'sales_start_q': 3
        },
        sales={
            'area_sqm': 80000,
            'avg_price_per_sqm': 240000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 8000,
            'soft_cost_mln': 800,
            'infra_cost_mln': 1600,
            'land_cost_mln': 800,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 1000, 1000, 0, 0, 0, 0],
            capex_infra_q=[400, 400, 400, 400, 0, 0, 0, 0],
            capex_soft_q=[160, 160, 160, 160, 0, 0, 0, 0],
            opex_q=[200, 200, 300, 300, 300, 300, 300, 300],
            vat_in_q=[100, 100, 100, 100, 50, 50, 50, 50],
            vat_out_q=[50, 50, 150, 150, 150, 150, 150, 150]
        )
    )

    inputs_dict = inputs.model_dump()
    result = optimize_project(inputs_dict)

    # Check optimization summary structure
    assert 'optimization' in result
    opt = result['optimization']

    required_fields = [
        'baseline_npv', 'baseline_irr', 'optimized_npv', 'optimized_irr',
        'housing_area_change_pct', 'infrastructure_change_pct',
        'constraints_satisfied', 'issues'
    ]

    for field in required_fields:
        assert field in opt, f"Optimization summary missing field: {field}"

    # Issues should be a list
    assert isinstance(opt['issues'], list), "Issues should be a list"

    # Changes should be percentages
    assert isinstance(opt['housing_area_change_pct'], (int, float)), "Housing change should be numeric"
    assert isinstance(opt['infrastructure_change_pct'], (int, float)), "Infra change should be numeric"
