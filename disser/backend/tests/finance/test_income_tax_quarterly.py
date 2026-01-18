"""Тесты квартального налога на прибыль."""

import pytest
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_income_tax_positive_profit():
    """Тест: налог при положительной прибыли."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 4,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 2,
            'sales_start_q': 2
        },
        sales={
            'area_sqm': 40000,
            'avg_price_per_sqm': 200000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 4000,
            'soft_cost_mln': 400,
            'infra_cost_mln': 800,
            'land_cost_mln': 400,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,  # 20% tax rate
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 0, 0],
            capex_infra_q=[500, 500, 0, 0],
            capex_soft_q=[200, 200, 0, 0],
            opex_q=[200, 200, 300, 300],  # Low OPEX for profit
            vat_in_q=[100, 100, 50, 50],
            vat_out_q=[50, 50, 100, 100]
        )
    )

    cf = build_cashflow(inputs)

    # Check quarters with profit have tax
    for q in [3, 4]:  # Later quarters should have profit
        ebit = cf.loc[cf['quarter'] == q, 'ebit'].iloc[0]
        tax = cf.loc[cf['quarter'] == q, 'income_tax'].iloc[0]

        if ebit > 0:
            expected_tax = ebit * 0.20
            assert abs(tax - expected_tax) < 1e-10, f"Tax Q{q}: {tax} vs {expected_tax}"
        else:
            assert tax == 0, f"Tax should be 0 for loss in Q{q}"

def test_income_tax_loss_carryover():
    """Тест: налог = 0 при убытке."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 4,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 3,
            'sales_start_q': 1
        },
        sales={
            'area_sqm': 40000,
            'avg_price_per_sqm': 100000,  # Low revenue
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 4000,
            'soft_cost_mln': 400,
            'infra_cost_mln': 800,
            'land_cost_mln': 400,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.30,  # 30% tax rate
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1500, 1500, 1000, 0],
            capex_infra_q=[500, 500, 300, 0],
            capex_soft_q=[200, 200, 100, 0],
            opex_q=[800, 800, 400, 200],  # High OPEX causing losses
            vat_in_q=[200, 200, 100, 50],
            vat_out_q=[100, 100, 150, 200]
        )
    )

    cf = build_cashflow(inputs)

    # Check that loss quarters have zero tax
    for q in range(1, 5):
        ebit = cf.loc[cf['quarter'] == q, 'ebit'].iloc[0]
        tax = cf.loc[cf['quarter'] == q, 'income_tax'].iloc[0]

        if ebit <= 0:
            assert tax == 0, f"Tax should be 0 for loss/EBIT=0 in Q{q}, got {tax}"
        else:
            expected_tax = ebit * 0.30
            assert abs(tax - expected_tax) < 1e-10, f"Tax Q{q}: {tax} vs {expected_tax}"

def test_ebit_calculation():
    """Тест расчёта EBIT."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 3,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 2,
            'sales_start_q': 2
        },
        sales={
            'area_sqm': 30000,
            'avg_price_per_sqm': 150000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 3000,
            'soft_cost_mln': 300,
            'infra_cost_mln': 600,
            'land_cost_mln': 300,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.25,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 0],
            capex_infra_q=[300, 300, 0],
            capex_soft_q=[100, 100, 0],
            opex_q=[200, 300, 400],  # Increasing OPEX
            vat_in_q=[80, 80, 40],
            vat_out_q=[40, 60, 100]
        )
    )

    cf = build_cashflow(inputs)

    # EBIT = revenue_net - opex
    for q in [1, 2, 3]:
        revenue_net = cf.loc[cf['quarter'] == q, 'revenue_net'].iloc[0]
        opex = cf.loc[cf['quarter'] == q, 'opex'].iloc[0]
        ebit_actual = cf.loc[cf['quarter'] == q, 'ebit'].iloc[0]
        ebit_expected = revenue_net - opex

        assert abs(ebit_actual - ebit_expected) < 1e-10, \
               f"EBIT Q{q}: {ebit_actual} vs {ebit_expected}"

def test_tax_rate_application():
    """Тест применения ставки налога."""
    tax_rates = [0.0, 0.10, 0.20, 0.30]  # Different tax rates to test

    for tax_rate in tax_rates:
        inputs = FinanceInput(
            timeline={
                't0': date(2026, 1, 1),
                'period_scale': 'quarter',
                'horizon_quarters': 2,
                'discount_rate_annual': 0.10,
                'construction_start_q': 1,
                'construction_end_q': 1,
                'sales_start_q': 1
            },
            sales={
                'area_sqm': 20000,
                'avg_price_per_sqm': 100000,
                'vat_included': True,
                'schedule': 'linear'
            },
            capex={
                'hard_cost_mln': 2000,
                'soft_cost_mln': 200,
                'infra_cost_mln': 400,
                'land_cost_mln': 200,
                'indexation_annual': 0.05,
                'vat_rate': 0.20
            },
            taxes={
                'income_tax_rate': tax_rate,
                'property_tax_mln': 0,
                'other_taxes_mln': 0
            },
            costs=Costs(
                capex_construction_q=[500, 0],
                capex_infra_q=[200, 0],
                capex_soft_q=[50, 0],
                opex_q=[100, 100],
                vat_in_q=[50, 20],
                vat_out_q=[30, 50]
            )
        )

        cf = build_cashflow(inputs)

        # Check Q2 has profit and correct tax calculation
        ebit_q2 = cf.loc[cf['quarter'] == 2, 'ebit'].iloc[0]
        tax_q2 = cf.loc[cf['quarter'] == 2, 'income_tax'].iloc[0]

        if ebit_q2 > 0:
            expected_tax = ebit_q2 * tax_rate
            assert abs(tax_q2 - expected_tax) < 1e-10, \
                   f"Tax rate {tax_rate}: {tax_q2} vs {expected_tax}"
        else:
            assert tax_q2 == 0, f"Tax should be 0 for loss with rate {tax_rate}"
