"""Тесты: квартальная шкала времени."""

import pytest
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput
from datetime import date

def test_quarterly_scale_only():
    """Тест: только квартальная шкала поддерживается."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 10,
            'discount_rate_annual': 0.12,
            'construction_start_q': 1,
            'construction_end_q': 6,
            'sales_start_q': 4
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
        }
    )

    cf = build_cashflow(inputs)

    # Check quarterly scale
    assert cf['period_scale'].iloc[0] == 'quarter'
    assert len(cf) == 10  # horizon_quarters = 10
    assert 'quarter' in cf.columns
    assert cf['quarter'].tolist() == list(range(1, 11))

    # No monthly logic allowed
    assert 'period' not in cf.columns or cf['period'].equals(cf['quarter'])
    assert not any('month' in col.lower() for col in cf.columns)

def test_arrays_equal_horizon_quarters():
    """Тест: все массивы равны horizon_quarters."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.12,
            'construction_start_q': 1,
            'construction_end_q': 5,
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
        }
    )

    cf = build_cashflow(inputs)

    # All arrays must have length = horizon_quarters
    expected_length = 8
    quarterly_arrays = [
        'revenue_net', 'revenue_gross', 'capex_gross', 'capex_net',
        'vat_input', 'vat_output', 'opex', 'ebit', 'income_tax',
        'operating_cf', 'investing_cf', 'fcf', 'fcf_discounted'
    ]

    for array_name in quarterly_arrays:
        assert array_name in cf.columns, f"Missing column: {array_name}"
        assert len(cf[array_name]) == expected_length, f"Array {array_name} length {len(cf[array_name])} != {expected_length}"

def test_no_monthly_indexation():
    """Тест: никакой месячной индексации."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 6,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 4,
            'sales_start_q': 3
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
            'indexation_annual': 0.08,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        }
    )

    cf = build_cashflow(inputs)

    # Check discount factor formula: df_q = 1/(1+r_annual)**(q/4)
    r_annual = inputs.timeline.discount_rate_annual

    for idx, row in cf.iterrows():
        q = row['quarter']
        expected_df = 1 / (1 + r_annual) ** (q / 4)
        actual_df = row['df']
        assert abs(actual_df - expected_df) < 1e-10, f"Monthly indexation detected at quarter {q}"

    # Check r_quarterly is calculated correctly
    r_quarterly_expected = (1 + r_annual) ** 0.25 - 1
    r_quarterly_actual = cf['r_quarterly'].iloc[0]
    assert abs(r_quarterly_actual - r_quarterly_expected) < 1e-10
