"""Расчёт свободного денежного потока (FCF)."""

from typing import List


def fcf_stream(revenue: List[float], capex: List[float], opex: List[float], tax: List[float]) -> List[float]:
    """Вычисляет FCF[t] = revenue[t] - capex[t] - opex[t] - tax[t]

    Args:
        revenue, capex, opex, tax: списки одинаковой длины horizon_periods

    Returns:
        Список fcf[t] длиной horizon_periods
    """
    n = len(revenue)
    fcf = []
    for t in range(n):
        rev_t = revenue[t]
        capex_t = capex[t] if t < len(capex) else 0.0
        opex_t = opex[t] if t < len(opex) else 0.0
        tax_t = tax[t] if t < len(tax) else 0.0
        fcf_t = rev_t - capex_t - opex_t - tax_t
        fcf.append(fcf_t)
    return fcf


