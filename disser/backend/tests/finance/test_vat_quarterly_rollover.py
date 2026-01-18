"""Тесты квартального VAT rollover."""

import pytest
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_vat_carryover_calculation():
    """Тест расчёта VAT carryover."""
    # Create test data with VAT rollover scenario
    vat_in_q = [100, 50, 200, 0, 150, 100]  # VAT input by quarter
    vat_out_q = [80, 80, 50, 300, 80, 200]  # VAT output by quarter

    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 6,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 4,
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
            capex_construction_q=[1000]*6,
            capex_infra_q=[500]*6,
            capex_soft_q=[200]*6,
            opex_q=[300]*6,
            vat_in_q=vat_in_q,
            vat_out_q=vat_out_q
        )
    )

    cf = build_cashflow(inputs)

    # Manual calculation of VAT payable with carryover
    carry = [0.0] * 7  # carry[0] = 0, carry[1..6]
    vat_payable_expected = []

    for q in range(1, 7):
        payable = max(vat_out_q[q-1] - vat_in_q[q-1] - carry[q-1], 0)
        vat_payable_expected.append(payable)
        carry[q] = max(carry[q-1] + vat_in_q[q-1] - vat_out_q[q-1], 0)

    # Check VAT payable calculation
    for q in range(6):
        actual_payable = cf.loc[cf['quarter'] == q+1, 'vat_payable'].iloc[0]
        assert abs(actual_payable - vat_payable_expected[q]) < 1e-10, \
               f"VAT payable Q{q+1}: {actual_payable} vs {vat_payable_expected[q]}"

    # Check carry amounts
    for q in range(1, 7):
        actual_carry = cf.loc[cf['quarter'] == q, 'vat_carry'].iloc[0]
        assert abs(actual_carry - carry[q]) < 1e-10, \
               f"VAT carry Q{q}: {actual_carry} vs {carry[q]}"

def test_vat_net_position():
    """Тест чистой позиции VAT."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 4,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 3,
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
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[800, 800, 800, 0],
            capex_infra_q=[400, 400, 400, 0],
            capex_soft_q=[160, 160, 160, 0],
            opex_q=[200, 200, 200, 200],
            vat_in_q=[200, 150, 100, 50],    # High input early
            vat_out_q=[50, 100, 200, 300]    # High output later
        )
    )

    cf = build_cashflow(inputs)

    # Early quarters: more VAT input than output
    q1_payable = cf.loc[cf['quarter'] == 1, 'vat_payable'].iloc[0]
    q1_carry = cf.loc[cf['quarter'] == 1, 'vat_carry'].iloc[0]
    assert q1_payable == 0, "Should have no payable in Q1"
    assert q1_carry > 0, "Should build carry in Q1"

    # Later quarters: more VAT output
    q4_payable = cf.loc[cf['quarter'] == 4, 'vat_payable'].iloc[0]
    assert q4_payable > 0, "Should have payable in Q4"

def test_vat_carryover_balance():
    """Тест баланса VAT carryover."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 3,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 2,
            'sales_start_q': 1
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
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[500, 500, 0],
            capex_infra_q=[250, 250, 0],
            capex_soft_q=[100, 100, 0],
            opex_q=[150, 150, 150],
            vat_in_q=[120, 80, 40],
            vat_out_q=[100, 120, 150]
        )
    )

    cf = build_cashflow(inputs)

    # Total VAT input should equal total VAT output + final carry
    total_vat_in = sum(cf['vat_input'])
    total_vat_out = sum(cf['vat_output'])
    total_vat_payable = sum(cf['vat_payable'])
    final_carry = cf['vat_carry'].iloc[-1]

    # Balance check: input = output + payable + final_carry
    balance_diff = abs(total_vat_in - (total_vat_out + total_vat_payable + final_carry))
    assert balance_diff < 1e-10, f"VAT balance error: {balance_diff}"
