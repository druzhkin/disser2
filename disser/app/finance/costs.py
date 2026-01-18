"""Расчёт потоков затрат: CAPEX, OPEX, налогов."""

from typing import List

from .schema import CalcRequest
from .profiles import build_profile


def _shift_right(vec: List[float], k: int) -> List[float]:
    """Сдвигает вектор вправо на k позиций, обрезая по длине."""
    if k <= 0:
        return vec[:]
    return [0.0] * k + vec


def capex_stream(inp: CalcRequest, areas: dict) -> List[float]:
    """Вычисляет поток CAPEX по периодам.

    Учитывает:
    - Профиль CAPEX
    - Старт затрат

    Returns:
        Список capex[t] длиной horizon_periods
    """
    n = inp.calendar.horizon_periods

    # Hard cost
    hard_res = areas["res_total"] * inp.cost.residential_per_m2
    hard_com = areas["com_total"] * inp.cost.commercial_per_m2
    hard_total = hard_res + hard_com

    # Soft cost
    soft = hard_total * inp.cost.soft_cost_pct_of_hard

    # Total CAPEX
    total_capex = hard_total + soft + inp.cost.infra_lump_sum + inp.cost.land_lump_sum

    # Профиль CAPEX
    capex_weights = build_profile(inp.calendar.capex_profile, n)
    capex_raw = [total_capex * w for w in capex_weights]

    # Сдвиг на старт затрат (costs_start_period - 1)
    start_shift = inp.calendar.costs_start_period - 1
    capex_shifted = _shift_right(capex_raw, start_shift)

    # Обрезаем до horizon_periods
    return capex_shifted[:n]


def opex_stream(inp: CalcRequest, revenue: List[float]) -> List[float]:
    """Вычисляет поток OPEX по периодам.

    OPEX[t] = revenue[t] * opex_pct_of_revenue + opex_fixed_per_period

    Returns:
        Список opex[t] длиной horizon_periods
    """
    n = inp.calendar.horizon_periods
    opex = []
    for t in range(n):
        rev_t = revenue[t] if t < len(revenue) else 0.0
        opex_t = rev_t * inp.cost.opex_pct_of_revenue + inp.cost.opex_fixed_per_period
        opex.append(opex_t)
    return opex


def tax_stream(inp: CalcRequest, revenue: List[float], capex: List[float], opex: List[float]) -> List[float]:
    """Вычисляет поток налогов по периодам (если include_tax=true).

    profit_before_tax[t] = revenue[t] - capex[t] - opex[t]
    tax[t] = max(profit_before_tax[t], 0) * tax_profit_pct

    Returns:
        Список tax[t] длиной horizon_periods (нули, если налоги отключены)
    """
    if not inp.finance.include_tax:
        return [0.0] * inp.calendar.horizon_periods

    n = inp.calendar.horizon_periods
    tax = []
    for t in range(n):
        rev_t = revenue[t] if t < len(revenue) else 0.0
        capex_t = capex[t] if t < len(capex) else 0.0
        opex_t = opex[t] if t < len(opex) else 0.0

        profit_before_tax = rev_t - capex_t - opex_t
        tax_t = max(profit_before_tax, 0.0) * inp.finance.tax_profit_pct
        tax.append(tax_t)
    return tax

