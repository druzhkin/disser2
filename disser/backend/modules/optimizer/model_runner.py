"""Запуск расчётов финансовой модели на основе CalcRequest."""

from typing import Dict

from app.finance.schema import CalcRequest
from app.finance.areas import compute_areas
from app.finance.revenue import revenue_stream
from app.finance.costs import capex_stream, opex_stream, tax_stream
from app.finance.cashflow import fcf_stream
from app.finance.metrics import npv, irr, payback, roi


def run_model(inp: CalcRequest) -> Dict[str, object]:
    """Выполняет полный расчёт финансовой модели.

    Args:
        inp: Входные данные CalcRequest.

    Returns:
        Словарь с площадями, потоками и KPI согласно спецификации API.
    """
    areas = compute_areas(inp)
    revenue = revenue_stream(inp, areas)
    capex = capex_stream(inp, areas)
    opex = opex_stream(inp, revenue)
    tax = tax_stream(inp, revenue, capex, opex)
    fcf = fcf_stream(revenue, capex, opex, tax)

    npv_val = npv(inp.finance.discount_rate, fcf)
    irr_val = irr(fcf)
    payback_val = payback(fcf)
    roi_val = roi(sum(revenue), sum(capex) + sum(opex))

    areas_payload = {k: float(v) for k, v in areas.items()}
    streams_payload = {
        "revenue": [float(x) for x in revenue],
        "capex": [float(x) for x in capex],
        "opex": [float(x) for x in opex],
        "tax": [float(x) for x in tax],
        "fcf": [float(x) for x in fcf],
    }
    kpi_payload = {
        "npv": float(round(npv_val, 2)),
        "irr": float(irr_val) if irr_val is not None else None,
        "payback_period": int(payback_val) if payback_val is not None else None,
        "roi": float(round(roi_val, 4)),
        "revenue_total": float(round(sum(revenue), 2)),
        "capex_total": float(round(sum(capex), 2)),
        "opex_total": float(round(sum(opex), 2)),
    }

    return {
        "periodicity": str(inp.calendar.periodicity),
        "horizon_periods": int(inp.calendar.horizon_periods),
        "areas": areas_payload,
        "streams": streams_payload,
        "kpi": kpi_payload,
        "results": {
            "areas": areas_payload,
            "streams": streams_payload,
            "kpi": kpi_payload,
        },
    }


__all__ = ["run_model"]

