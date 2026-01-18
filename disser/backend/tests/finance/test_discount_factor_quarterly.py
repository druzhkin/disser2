"""Тесты квартального дисконт-фактора."""

import pytest
import math
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput
from datetime import date

def test_discount_factor_quarterly():
    """Тест точной формулы квартального дисконт-фактора."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'horizon_periods': 12,
            'period_type': 'quarter',
            'discount_rate_annual': 0.12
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

    # Test discount factor formula: df_q = 1 / (1 + r_annual)**(q/4)
    rate = inputs.timeline.discount_rate_annual

    for idx, row in cf.iterrows():
        quarter = row['period']
        expected_df = 1 / (1 + rate) ** (quarter / 4)
        actual_df = row['df']

        assert abs(actual_df - expected_df) < 1e-10, \
               f"Quarterly discount factor mismatch at quarter {quarter}: {actual_df} vs {expected_df}"

def test_quarterly_vs_monthly_consistency():
    """Тест согласованности квартального и месячного дисконтирования."""
    # Quarterly calculation
    inputs_quarterly = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'horizon_periods': 12,
            'period_type': 'quarter',
            'discount_rate_annual': 0.10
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

    # Monthly calculation for equivalent period (12 quarters * 3 months = 36 months)
    inputs_monthly = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'horizon_periods': 36,
            'period_type': 'month',
            'discount_rate_annual': 0.10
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

    cf_quarterly = build_cashflow(inputs_quarterly)
    cf_monthly = build_cashflow(inputs_monthly)

    # Compare discount factors at equivalent time points
    # Quarter 12 should correspond to month 36 (12 quarters * 3 months = 36 months)
    quarterly_df_q12 = cf_quarterly.loc[cf_quarterly['period'] == 12, 'df'].iloc[0]
    monthly_df_p36 = cf_monthly.loc[cf_monthly['period'] == 36, 'df'].iloc[0]

    assert abs(quarterly_df_q12 - monthly_df_p36) < 1e-10, \
           f"Quarterly and monthly DF should match at equivalent times: {quarterly_df_q12} vs {monthly_df_p36}"

def test_period_type_detection():
    """Тест определения типа периода."""
    # Monthly input
    inputs_monthly = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'horizon_periods': 36,
            'period_type': 'month',
            'discount_rate_annual': 0.12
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

    cf_monthly = build_cashflow(inputs_monthly)

    # Quarterly input
    inputs_quarterly = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'horizon_periods': 12,
            'period_type': 'quarter',
            'discount_rate_annual': 0.12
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

    cf_quarterly = build_cashflow(inputs_quarterly)

    # Check period type is stored correctly
    assert cf_monthly['period_type'].iloc[0] == 'month'
    assert cf_quarterly['period_type'].iloc[0] == 'quarter'

    # Check months_per_period
    assert cf_monthly['months_per_period'].iloc[0] == 1
    assert cf_quarterly['months_per_period'].iloc[0] == 3
