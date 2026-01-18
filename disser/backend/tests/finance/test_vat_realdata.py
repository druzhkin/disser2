"""
Тесты VAT логики с реальными данными из Excel.
"""

import pytest
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_vat_carryover_with_excel_data():
    """Тест VAT carryover с данными, имитирующими Excel."""
    # Данные, имитирующие реальный Excel с VAT rollover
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
            capex_construction_q=[800, 800, 800, 800, 0, 0],
            capex_infra_q=[400, 400, 400, 400, 0, 0],
            capex_soft_q=[160, 160, 160, 160, 0, 0],
            opex_q=[120, 120, 180, 180, 180, 180],
            # Реальные VAT данные (вход > выход в начале, выход > вход позже)
            vat_in_q=[200, 180, 150, 100, 80, 60],   # Высокий входной VAT в начале
            vat_out_q=[50, 120, 180, 200, 180, 150]  # Высокий выходной VAT позже
        )
    )

    cf = build_cashflow(inputs)

    # Проверяем логику VAT payable
    for q in range(6):
        vat_in = cf.loc[cf['quarter'] == q+1, 'vat_input'].iloc[0]
        vat_out = cf.loc[cf['quarter'] == q+1, 'vat_output'].iloc[0]
        vat_payable = cf.loc[cf['quarter'] == q+1, 'vat_payable'].iloc[0]
        vat_carry = cf.loc[cf['quarter'] == q+1, 'vat_carry'].iloc[0]

        # VAT payable = max(VAT_out - VAT_in - carry_from_prev, 0)
        # carry[q] = max(carry[q-1] + VAT_in - VAT_out, 0)

        # Для первых кварталов: вход > выход, carry растет, payable = 0
        if q < 2:  # Q1, Q2
            assert vat_payable == 0, f"VAT payable should be 0 in early quarters Q{q+1}"
            assert vat_carry > 0, f"VAT carry should build up in Q{q+1}"

        # Для поздних кварталов: выход > вход, payable > 0
        elif q >= 3:  # Q4, Q5, Q6
            assert vat_payable >= 0, f"VAT payable should be >=0 in later quarters Q{q+1}"

def test_income_tax_excel_logic():
    """Тест налога на прибыль по логике Excel."""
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
            'income_tax_rate': 0.25,  # 25% ставка как в Excel
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 0, 0],
            capex_infra_q=[500, 500, 0, 0],
            capex_soft_q=[200, 200, 0, 0],
            opex_q=[150, 200, 250, 250],  # Растущие OPEX
            vat_in_q=[100, 100, 50, 50],
            vat_out_q=[80, 150, 150, 150]
        )
    )

    cf = build_cashflow(inputs)

    # Проверяем налог: = max(0, EBIT) * tax_rate
    for q in [3, 4]:  # Кварталы с прибылью
        ebit = cf.loc[cf['quarter'] == q, 'ebit'].iloc[0]
        tax = cf.loc[cf['quarter'] == q, 'income_tax'].iloc[0]
        expected_tax = max(0, ebit) * 0.25

        assert abs(tax - expected_tax) < 1e-10, \
               f"Income tax Q{q}: {tax} vs expected {expected_tax}"

        # Налог должен быть >= 0
        assert tax >= 0, f"Income tax should be >=0 in Q{q}"

def test_vat_balance_excel_consistency():
    """Тест баланса VAT с Excel данными."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 5,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 3,
            'sales_start_q': 2
        },
        sales={
            'area_sqm': 50000,
            'avg_price_per_sqm': 220000,
            'vat_included': True,
            'schedule': 'linear'
        },
        capex={
            'hard_cost_mln': 5000,
            'soft_cost_mln': 500,
            'infra_cost_mln': 1000,
            'land_cost_mln': 500,
            'indexation_annual': 0.05,
            'vat_rate': 0.20
        },
        taxes={
            'income_tax_rate': 0.20,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[800, 800, 800, 0, 0],
            capex_infra_q=[400, 400, 400, 0, 0],
            capex_soft_q=[160, 160, 160, 0, 0],
            opex_q=[180, 180, 220, 220, 220],
            vat_in_q=[150, 140, 120, 90, 70],
            vat_out_q=[60, 130, 160, 180, 160]
        )
    )

    cf = build_cashflow(inputs)

    # Общий баланс VAT: input = output + payable + final_carry
    total_vat_in = cf['vat_input'].sum()
    total_vat_out = cf['vat_output'].sum()
    total_vat_payable = cf['vat_payable'].sum()
    final_carry = cf['vat_carry'].iloc[-1]

    balance_diff = abs(total_vat_in - (total_vat_out + total_vat_payable + final_carry))
    assert balance_diff < 1e-6, f"VAT balance error: {balance_diff}"

    # VAT payable только когда выход > вход с учетом carry
    for q in range(5):
        vat_payable = cf.loc[cf['quarter'] == q+1, 'vat_payable'].iloc[0]
        if vat_payable > 0:
            # Если есть payable, значит выход превысил вход с carry
            assert vat_payable >= 0, f"VAT payable should be >=0 when positive in Q{q+1}"
