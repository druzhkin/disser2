"""Loader for complete financial model from Excel."""

from typing import Any, Dict

from backend.core.logger import get_logger
from backend.models.financial_model import FinancialModel
from backend.parsers.parse_fm import parse_fm
from backend.parsers.parse_inputs import parse_inputs

log = get_logger("financial_model_loader")


def load_financial_model() -> FinancialModel:
    """
    Load complete financial model from Excel.

    Returns:
        FinancialModel: Complete financial model

    Raises:
        FileNotFoundError: If Excel file not found
        ValueError: If data validation fails
    """
    try:
        log.info("Loading complete financial model...")

        # Parse data from Excel
        fm_data = parse_fm()
        inputs_data = parse_inputs()

        log.info("Parsed FM sheet and inputs")

        # Create FinancialModel instance
        financial_model = FinancialModel(
            timeline=fm_data["timeline"],
            tep=fm_data["tep"],
            revenue=fm_data["revenue"],
            capex=fm_data["capex"],
            financing=fm_data["financing"],
            taxes=fm_data["taxes"],
            cashflow=fm_data["cashflow"],
            kpi=fm_data["kpi"],
        )

        log.info("Financial model loaded successfully")
        log.info(
            "KPI Summary: NPV=%.2f млрд ₽, IRR=%.2f%%, LLCR=%.2f",
            financial_model.kpi.npv / 1e9,
            financial_model.kpi.irr * 100,
            financial_model.kpi.llcr,
        )

        return financial_model

    except Exception as exc:
        log.error("Error loading financial model: %s", exc)
        raise


def get_kpi_summary() -> Dict[str, Any]:
    """
    Get brief KPI summary.

    Returns:
        Dict with key performance indicators
    """
    fm = load_financial_model()

    summary = {
        "npv": round(fm.kpi.npv, 2),
        "npv_billion": round(fm.kpi.npv / 1e9, 2),
        "irr": round(fm.kpi.irr, 4),
        "irr_percent": round(fm.kpi.irr * 100, 2),
        "llcr": round(fm.kpi.llcr, 2),
        "net_profit": round(fm.kpi.net_profit, 2),
        "net_profit_billion": round(fm.kpi.net_profit / 1e9, 2),
        "total_revenue": round(fm.revenue.total, 2),
        "total_revenue_billion": round(fm.revenue.total / 1e9, 2),
        "total_capex": round(fm.capex.total, 2),
        "total_capex_billion": round(fm.capex.total / 1e9, 2),
    }

    log.info("KPI summary generated")
    return summary


def get_tep_summary() -> Dict[str, Any]:
    """
    Get TEP (Technical-Economic Parameters) summary.

    Returns:
        Dict with TEP data
    """
    fm = load_financial_model()

    return {
        "site_area_ga": fm.tep.site_area_ga,
        "residential_area": fm.tep.residential_area,
        "commercial_area": fm.tep.commercial_area,
        "gfa": fm.tep.gfa,
        "density": fm.tep.residential_area / (fm.tep.site_area_ga * 10000),
    }


def get_cashflow_summary() -> Dict[str, Any]:
    """
    Get cash flow summary.

    Returns:
        Dict with cashflow statistics
    """
    fm = load_financial_model()

    fcf = fm.cashflow.free
    ocf = fm.cashflow.operating
    icf = fm.cashflow.investing

    return {
        "total_fcf": round(sum(fcf), 2),
        "total_ocf": round(sum(ocf), 2),
        "total_icf": round(sum(icf), 2),
        "periods": len(fcf),
        "avg_fcf": round(sum(fcf) / len(fcf), 2),
        "min_fcf": round(min(fcf), 2),
        "max_fcf": round(max(fcf), 2),
    }

