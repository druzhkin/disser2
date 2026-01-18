"""Расчёт денежных потоков финансовой модели."""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Literal
from backend.models.finance_inputs import FinanceInput

# Fixed period scale for the entire system
PeriodScale = Literal["quarter"]

def calculate_sales_schedule(horizon_months: int, schedule_type: str = "linear") -> List[float]:
    """
    Расчёт доли продаж по месяцам согласно графику.

    Для S-кривой: первые 20% продаж в первых 30% периода,
    последние 20% в последних 20% периода.
    """
    if schedule_type == "linear":
        # Простое равномерное распределение
        return [1.0 / horizon_months] * horizon_months
    elif schedule_type == "front_loaded":
        # S-кривая: ускоренное начало
        months = list(range(1, horizon_months + 1))
        # Нормализация времени: 0 to 1
        t_norm = [(m - 1) / (horizon_months - 1) for m in months]

        # S-кривая логика: первые 20% в первых 30%, последние 20% в последних 20%
        shares = []
        for t in t_norm:
            if t <= 0.3:  # Первые 30% времени
                # Первые 20% продаж
                share = 0.2 * (t / 0.3)
            elif t <= 0.8:  # Средние 50% времени
                # Средние 60% продаж
                share = 0.2 + 0.6 * ((t - 0.3) / 0.5)
            else:  # Последние 20% времени
                # Последние 20% продаж
                share = 0.8 + 0.2 * ((t - 0.8) / 0.2)
            shares.append(share)

        # Дифференцирование для получения помесячных долей
        monthly_shares = [shares[0]]
        for i in range(1, len(shares)):
            monthly_shares.append(shares[i] - shares[i-1])

        # Нормализация
        total = sum(monthly_shares)
        return [s / total for s in monthly_shares]
    else:  # back_loaded
        # Обратная S-кривая
        months = list(range(1, horizon_months + 1))
        t_norm = [(m - 1) / (horizon_months - 1) for m in months]

        shares = []
        for t in t_norm:
            if t <= 0.2:  # Первые 20% времени
                # Первые 20% продаж
                share = 0.2 * (t / 0.2)
            elif t <= 0.7:  # Средние 50% времени
                # Средние 60% продаж
                share = 0.2 + 0.6 * ((t - 0.2) / 0.5)
            else:  # Последние 30% времени
                # Последние 20% продаж
                share = 0.8 + 0.2 * ((t - 0.7) / 0.3)
            shares.append(share)

        monthly_shares = [shares[0]]
        for i in range(1, len(shares)):
            monthly_shares.append(shares[i] - shares[i-1])

        total = sum(monthly_shares)
        return [s / total for s in monthly_shares]

def calculate_construction_schedule(construction_months: int, total_months: int) -> List[float]:
    """
    Расчёт графика строительства (S-кривая).

    Аналогично продажам: первые 20% работ в первых 30% периода,
    последние 20% в последних 20% периода.
    """
    if construction_months >= total_months:
        # Строительство на весь период
        return [1.0 / total_months] * total_months

    # S-кривая для строительства
    months = list(range(1, total_months + 1))

    # Только в период строительства
    shares = []
    for m in months:
        if m <= construction_months:
            # Нормализация времени строительства
            t_norm = (m - 1) / (construction_months - 1)

            if t_norm <= 0.3:  # Первые 30% времени строительства
                # Первые 20% работ
                share = 0.2 * (t_norm / 0.3)
            elif t_norm <= 0.8:  # Средние 50% времени строительства
                # Средние 60% работ
                share = 0.2 + 0.6 * ((t_norm - 0.3) / 0.5)
            else:  # Последние 20% времени строительства
                # Последние 20% работ
                share = 0.8 + 0.2 * ((t_norm - 0.8) / 0.2)
        else:
            share = 1.0  # После завершения строительства 100%

        shares.append(share)

    # Дифференцирование для получения помесячных долей
    monthly_shares = [shares[0]]
    for i in range(1, len(shares)):
        monthly_shares.append(shares[i] - shares[i-1])

    # Нормализация
    total = sum(monthly_shares)
    return [s / total for s in monthly_shares]

def build_cashflow(inputs: FinanceInput) -> pd.DataFrame:
    """
    Строит DataFrame с квартальными денежными потоками.

    Returns:
        DataFrame с колонками: quarter, revenue_net, capex_net, vat_output,
        vat_input, income_tax, fcf, df, fcf_discounted
    """
    timeline = inputs.timeline
    sales = inputs.sales
    capex = inputs.capex
    taxes = inputs.taxes

    # Validate quarterly scale
    assert timeline.period_scale == "quarter", "Only quarterly scale supported"
    assert hasattr(timeline, 'horizon_quarters'), "Timeline must have horizon_quarters"

    # Создаем timeline
    quarters = list(range(1, timeline.horizon_quarters + 1))
    df = pd.DataFrame({'quarter': quarters})
    df['period_scale'] = timeline.period_scale

    # Log quarterly scale
    import logging
    logging.info(f"Finance model set to QUARTER scale, N={timeline.horizon_quarters}")

    # Assert no monthly logic
    assert 'horizon_periods' not in dir(timeline), "No monthly period fields allowed"
    assert not hasattr(timeline, 'period_type'), "No period_type field - fixed to quarter"

    # 1. Revenue calculation from Excel quarterly data
    # In real implementation, this comes from inputs.revenue.revenue_q array
    # For now, assume we have quarterly revenue data
    if hasattr(inputs, 'revenue') and hasattr(inputs.revenue, 'revenue_q'):
        revenue_quarters = inputs.revenue.revenue_q
    else:
        # Fallback: uniform distribution (will be replaced by real Excel data)
        total_revenue = sales.area_sqm * sales.avg_price_per_sqm
        revenue_quarters = [total_revenue / timeline.horizon_quarters] * timeline.horizon_quarters

    # Apply VAT logic
    if sales.vat_included:
        revenue_gross_quarters = revenue_quarters
        revenue_net_quarters = [rg / (1 + capex.vat_rate) for rg in revenue_gross_quarters]
        vat_output_quarters = [rg - rn for rg, rn in zip(revenue_gross_quarters, revenue_net_quarters)]
    else:
        revenue_net_quarters = revenue_quarters
        vat_output_quarters = [rn * capex.vat_rate for rn in revenue_net_quarters]
        revenue_gross_quarters = [rn + vo for rn, vo in zip(revenue_net_quarters, vat_output_quarters)]

    df['revenue_net'] = revenue_net_quarters
    df['vat_output'] = vat_output_quarters
    df['revenue_gross'] = revenue_gross_quarters
    
    # 2. CAPEX calculation from quarterly Excel data
    if hasattr(inputs, 'costs') and inputs.costs:
        # Use real quarterly data from Excel
        capex_construction_q = inputs.costs.capex_construction_q
        capex_infra_q = inputs.costs.capex_infra_q
        capex_soft_q = inputs.costs.capex_soft_q
        vat_in_q = inputs.costs.vat_in_q

        # Validate array lengths
        expected_length = timeline.horizon_quarters
        assert len(capex_construction_q) == expected_length, f"capex_construction_q length mismatch: {len(capex_construction_q)} vs {expected_length}"
        assert len(capex_infra_q) == expected_length, f"capex_infra_q length mismatch"
        assert len(capex_soft_q) == expected_length, f"capex_soft_q length mismatch"
        assert len(vat_in_q) == expected_length, f"vat_in_q length mismatch"

        # Calculate total CAPEX per quarter
        capex_gross_quarters = [c + i + s for c, i, s in zip(capex_construction_q, capex_infra_q, capex_soft_q)]
        vat_input_quarters = vat_in_q
    else:
        # Fallback: calculate from base costs with quarterly distribution
        total_capex_gross = (capex.hard_cost_mln + capex.soft_cost_mln +
                           capex.infra_cost_mln + capex.land_cost_mln) * 1e6
        capex_per_quarter = total_capex_gross / timeline.horizon_quarters

        capex_gross_quarters = []
        vat_input_quarters = []

        for quarter in quarters:
            # Simple quarterly indexation
            index_factor = (1 + capex.indexation_annual) ** ((quarter - 1) / 4)
            capex_gross = capex_per_quarter * index_factor
            capex_gross_quarters.append(capex_gross)

            # VAT input only for hard, soft, infra (land is VAT-free)
            vatable_ratio = (capex.hard_cost_mln + capex.soft_cost_mln + capex.infra_cost_mln) / (capex.hard_cost_mln + capex.soft_cost_mln + capex.infra_cost_mln + capex.land_cost_mln)
            vat_input = capex_per_quarter * index_factor * vatable_ratio * capex.vat_rate
            vat_input_quarters.append(vat_input)

    df['capex_gross'] = capex_gross_quarters
    df['vat_input'] = vat_input_quarters
    df['capex_net'] = df['capex_gross'] - df['vat_input']
    
    # 3. OPEX calculation from Excel quarterly data
    if hasattr(inputs, 'costs') and inputs.costs and hasattr(inputs.costs, 'opex_q'):
        opex_quarters = inputs.costs.opex_q
        assert len(opex_quarters) == timeline.horizon_quarters, "opex_q length mismatch"
    else:
        # Fallback: 2% of total revenue annually, distributed quarterly
        annual_opex = sum(revenue_gross_quarters) * 0.02
        quarterly_opex = annual_opex / 4
        opex_quarters = [quarterly_opex] * timeline.horizon_quarters

    df['opex'] = opex_quarters

    # 4. VAT rollover calculation
    if hasattr(inputs, 'costs') and inputs.costs and hasattr(inputs.costs, 'vat_out_q'):
        vat_out_quarters = inputs.costs.vat_out_q
        assert len(vat_out_quarters) == timeline.horizon_quarters, "vat_out_q length mismatch"
    else:
        # Use calculated VAT output
        vat_out_quarters = vat_output_quarters

    # VAT payable with carryover
    vat_carry = [0.0] * (timeline.horizon_quarters + 1)  # carry[0] = 0
    vat_payable_quarters = []

    for q in quarters:
        vat_payable = max(vat_out_quarters[q-1] - vat_input_quarters[q-1] - vat_carry[q-1], 0)
        vat_payable_quarters.append(vat_payable)
        vat_carry[q] = max(vat_carry[q-1] + vat_input_quarters[q-1] - vat_out_quarters[q-1], 0)

    df['vat_payable'] = vat_payable_quarters
    df['vat_carry'] = vat_carry[1:]  # Remove initial carry=0

    # 5. Income tax calculation
    # EBIT = Revenue_net - OPEX
    df['ebit'] = df['revenue_net'] - df['opex']

    # Income tax: max(0, EBIT) * tax_rate
    df['income_tax'] = df['ebit'].apply(lambda x: max(0, x) * taxes.income_tax_rate)
    
    # 6. Cash flows calculation - quarterly
    # Operating CF: revenue_net - opex - income_tax + vat_input - vat_payable
    df['operating_cf'] = (df['revenue_net'] - df['opex'] - df['income_tax'] +
                         df['vat_input'] - df['vat_payable'])

    # Investing CF: -capex_net
    df['investing_cf'] = -df['capex_net']

    # Financing CF: 0 (no financing assumed)
    df['financing_cf'] = 0

    # FCF: Operating + Investing + Financing
    df['fcf'] = df['operating_cf'] + df['investing_cf'] + df['financing_cf']

    # Quarterly discount factors: r_q = (1 + r_annual)**(1/4) - 1
    r_quarterly = (1 + timeline.discount_rate_annual) ** 0.25 - 1
    df['r_quarterly'] = r_quarterly
    df['df'] = 1 / (1 + r_quarterly) ** df['quarter']

    # Discounted FCF
    df['fcf_discounted'] = df['fcf'] * df['df']
    
    return df
