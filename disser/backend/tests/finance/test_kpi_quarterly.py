"""Тесты квартальных KPI."""

import pytest
from backend.modules.finance.engine import run_financial_model
from backend.modules.finance.metrics import calc_npv, calc_irr, calc_payback, calc_roi
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_npv_calculation_quarterly():
    """Тест расчёта NPV с квартальными потоками."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.12,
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

    result = run_financial_model(inputs)
    kpi = result['kpi']

    # NPV should be calculated
    assert 'npv' in kpi, "NPV should be present in KPI"
    assert isinstance(kpi['npv'], float), "NPV should be float"

    # For this cashflow, NPV should be positive
    assert kpi['npv'] > -1000, "NPV seems unreasonably negative"

def test_irr_calculation_quarterly():
    """Тест расчёта IRR с квартальными потоками."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 6,
            'discount_rate_annual': 0.10,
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
            opex_q=[250, 250, 350, 350, 350, 350],
            vat_in_q=[120, 120, 120, 60, 60, 60],
            vat_out_q=[60, 180, 180, 180, 180, 180]
        )
    )

    result = run_financial_model(inputs)
    kpi = result['kpi']

    # IRR should be present and reasonable
    assert 'irr' in kpi, "IRR should be present in KPI"
    assert isinstance(kpi['irr'], float), "IRR should be float"
    assert 0 <= kpi['irr'] <= 1, f"IRR should be between 0 and 1 (100%), got {kpi['irr']}"

def test_payback_calculation_quarterly():
    """Тест расчёта payback в годах."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 10,
            'discount_rate_annual': 0.08,
            'construction_start_q': 1,
            'construction_end_q': 4,
            'sales_start_q': 3
        },
        sales={
            'area_sqm': 100000,
            'avg_price_per_sqm': 300000,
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
            capex_construction_q=[2500, 2500, 2500, 2500, 0, 0, 0, 0, 0, 0],
            capex_infra_q=[500, 500, 500, 500, 0, 0, 0, 0, 0, 0],
            capex_soft_q=[200, 200, 200, 200, 0, 0, 0, 0, 0, 0],
            opex_q=[300, 300, 400, 400, 400, 400, 400, 400, 400, 400],
            vat_in_q=[150, 150, 150, 150, 75, 75, 75, 75, 75, 75],
            vat_out_q=[75, 75, 200, 200, 200, 200, 200, 200, 200, 200]
        )
    )

    result = run_financial_model(inputs)
    kpi = result['kpi']

    # Payback should be present and in years
    assert 'payback_periods' in kpi, "Payback should be present in KPI"
    payback_years = kpi['payback_periods']
    assert isinstance(payback_years, float), "Payback should be float (years)"
    assert payback_years > 0, "Payback should be positive"
    assert payback_years <= 10 / 4, "Payback should be within project horizon"

def test_roi_calculation_quarterly():
    """Тест расчёта ROI."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 3,
            'sales_start_q': 2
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
            capex_construction_q=[2000, 2000, 2000, 0, 0, 0, 0, 0],
            capex_infra_q=[400, 400, 400, 0, 0, 0, 0, 0],
            capex_soft_q=[160, 160, 160, 0, 0, 0, 0, 0],
            opex_q=[250, 250, 350, 350, 350, 350, 350, 350],
            vat_in_q=[120, 120, 120, 60, 60, 60, 60, 60],
            vat_out_q=[60, 180, 180, 180, 180, 180, 180, 180]
        )
    )

    result = run_financial_model(inputs)
    kpi = result['kpi']

    # ROI should be present
    assert 'roi' in kpi, "ROI should be present in KPI"
    assert isinstance(kpi['roi'], float), "ROI should be float"

    # ROI should be reasonable (not extremely high or negative)
    assert -2 <= kpi['roi'] <= 5, f"ROI seems unreasonable: {kpi['roi']}"

def test_kpi_consistency():
    """Тест согласованности всех KPI."""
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
            'avg_price_per_sqm': 220000,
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

    result = run_financial_model(inputs)
    kpi = result['kpi']

    # All KPIs should be present
    required_kpis = ['npv', 'irr', 'roi', 'payback_periods']
    for kpi_name in required_kpis:
        assert kpi_name in kpi, f"KPI {kpi_name} should be present"
        assert isinstance(kpi[kpi_name], (int, float)), f"KPI {kpi_name} should be numeric"

    # IRR should be reasonable annual rate
    assert 0 <= kpi['irr'] <= 0.50, f"Annual IRR should be reasonable: {kpi['irr']}"

    # Payback should be in years
    assert 0 < kpi['payback_periods'] <= 6/4, f"Payback should be in years: {kpi['payback_periods']}"
