"""Тесты согласованности квартальных денежных потоков."""

import pytest
from backend.modules.finance.cashflow import build_cashflow
from backend.models.finance_inputs import FinanceInput, Costs
from datetime import date

def test_capex_only_in_construction_quarters():
    """Тест: CAPEX только в кварталах строительства."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 8,
            'discount_rate_annual': 0.10,
            'construction_start_q': 2,  # Construction from Q2
            'construction_end_q': 5,    # to Q5
            'sales_start_q': 4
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
            capex_construction_q=[0, 500, 500, 500, 500, 0, 0, 0],  # CAPEX in Q2-Q5
            capex_infra_q=[0, 250, 250, 250, 250, 0, 0, 0],
            capex_soft_q=[0, 100, 100, 100, 100, 0, 0, 0],
            opex_q=[100, 100, 100, 100, 100, 100, 100, 100],
            vat_in_q=[50, 50, 50, 50, 50, 20, 20, 20],
            vat_out_q=[20, 20, 50, 50, 50, 80, 80, 80]
        )
    )

    cf = build_cashflow(inputs)

    # Check CAPEX only in construction quarters (Q2-Q5)
    for q in range(1, 9):
        capex_gross = cf.loc[cf['quarter'] == q, 'capex_gross'].iloc[0]
        capex_net = cf.loc[cf['quarter'] == q, 'capex_net'].iloc[0]

        if 2 <= q <= 5:  # Construction quarters
            assert capex_gross > 0, f"CAPEX should be >0 in construction Q{q}"
            assert capex_net > 0, f"Net CAPEX should be >0 in construction Q{q}"
        else:  # Non-construction quarters
            assert capex_gross == 0, f"CAPEX should be 0 outside construction in Q{q}"
            assert capex_net == 0, f"Net CAPEX should be 0 outside construction in Q{q}"

def test_revenue_starts_at_sales_start():
    """Тест: выручка начинается с sales_start_q."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 6,
            'discount_rate_annual': 0.10,
            'construction_start_q': 1,
            'construction_end_q': 3,
            'sales_start_q': 3  # Sales start at Q3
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
            capex_construction_q=[600, 600, 600, 0, 0, 0],
            capex_infra_q=[300, 300, 300, 0, 0, 0],
            capex_soft_q=[120, 120, 120, 0, 0, 0],
            opex_q=[100, 100, 150, 150, 150, 150],
            vat_in_q=[60, 60, 60, 30, 30, 30],
            vat_out_q=[20, 20, 80, 80, 80, 80]
        )
    )

    cf = build_cashflow(inputs)

    # Check revenue starts at sales_start_q (Q3)
    for q in range(1, 7):
        revenue_net = cf.loc[cf['quarter'] == q, 'revenue_net'].iloc[0]
        revenue_gross = cf.loc[cf['quarter'] == q, 'revenue_gross'].iloc[0]
        vat_output = cf.loc[cf['quarter'] == q, 'vat_output'].iloc[0]

        if q >= 3:  # Sales quarters
            assert revenue_net > 0, f"Revenue should be >0 from sales start Q{q}"
            assert revenue_gross > 0, f"Gross revenue should be >0 from sales start Q{q}"
            assert vat_output > 0, f"VAT output should be >0 from sales start Q{q}"
        else:  # Pre-sales quarters
            assert revenue_net == 0, f"Revenue should be 0 before sales start in Q{q}"
            assert revenue_gross == 0, f"Gross revenue should be 0 before sales start in Q{q}"
            # VAT output can be 0 or positive depending on calculation

def test_opex_present_all_quarters():
    """Тест: OPEX присутствует во всех кварталах."""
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
            'avg_price_per_sqm': 180000,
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
            capex_construction_q=[500, 500, 500, 0, 0],
            capex_infra_q=[250, 250, 250, 0, 0],
            capex_soft_q=[100, 100, 100, 0, 0],
            opex_q=[150, 150, 150, 150, 150],  # OPEX all quarters
            vat_in_q=[50, 50, 50, 25, 25],
            vat_out_q=[25, 75, 75, 75, 75]
        )
    )

    cf = build_cashflow(inputs)

    # OPEX should be present in all quarters
    for q in range(1, 6):
        opex = cf.loc[cf['quarter'] == q, 'opex'].iloc[0]
        assert opex > 0, f"OPEX should be >0 in all quarters Q{q}"

def test_fcf_calculation_integrity():
    """Тест целостности расчёта FCF."""
    inputs = FinanceInput(
        timeline={
            't0': date(2026, 1, 1),
            'period_scale': 'quarter',
            'horizon_quarters': 4,
            'discount_rate_annual': 0.12,
            'construction_start_q': 1,
            'construction_end_q': 2,
            'sales_start_q': 2
        },
        sales={
            'area_sqm': 40000,
            'avg_price_per_sqm': 160000,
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
            'income_tax_rate': 0.25,
            'property_tax_mln': 0,
            'other_taxes_mln': 0
        },
        costs=Costs(
            capex_construction_q=[1000, 1000, 0, 0],
            capex_infra_q=[400, 400, 0, 0],
            capex_soft_q=[160, 160, 0, 0],
            opex_q=[200, 200, 250, 250],
            vat_in_q=[100, 100, 50, 50],
            vat_out_q=[50, 150, 150, 150]
        )
    )

    cf = build_cashflow(inputs)

    # FCF = Operating CF + Investing CF + Financing CF
    for q in range(1, 5):
        operating_cf = cf.loc[cf['quarter'] == q, 'operating_cf'].iloc[0]
        investing_cf = cf.loc[cf['quarter'] == q, 'investing_cf'].iloc[0]
        financing_cf = cf.loc[cf['quarter'] == q, 'financing_cf'].iloc[0]
        fcf_actual = cf.loc[cf['quarter'] == q, 'fcf'].iloc[0]

        fcf_expected = operating_cf + investing_cf + financing_cf
        assert abs(fcf_actual - fcf_expected) < 1e-10, \
               f"FCF calculation error Q{q}: {fcf_actual} vs {fcf_expected}"
