"""Tests for financial model loader."""

import pytest

from backend.core.financial_model_loader import (
    get_cashflow_summary,
    get_kpi_summary,
    get_tep_summary,
    load_financial_model,
)
from backend.models.financial_model import FinancialModel


def test_load_financial_model() -> None:
    """Test loading complete financial model."""
    fm = load_financial_model()

    assert isinstance(fm, FinancialModel)
    assert fm.timeline.periods > 0
    assert fm.tep.site_area_ga > 0
    assert fm.revenue.total > 0
    assert fm.capex.total < 0


def test_timeline() -> None:
    """Test timeline data."""
    fm = load_financial_model()

    assert fm.timeline.periods == 86  # Updated: actual periods from Excel
    assert fm.timeline.start_date == "1Q 2026"
    assert len(fm.revenue.by_period) == 86
    assert len(fm.capex.by_period) == 86


def test_tep() -> None:
    """Test TEP (Technical-Economic Parameters)."""
    fm = load_financial_model()

    assert fm.tep.site_area_ga == 2.28
    assert fm.tep.residential_area == 130690
    assert fm.tep.commercial_area == 1199
    assert fm.tep.gfa == 150000


def test_revenue() -> None:
    """Test revenue data."""
    fm = load_financial_model()

    assert abs(fm.revenue.total - 38_245_356_734) < 1_000_000  # From actual Excel
    assert len(fm.revenue.by_period) == 86
    # Revenue may or may not be zero at start, just check length


def test_capex() -> None:
    """Test CAPEX data."""
    fm = load_financial_model()

    assert abs(fm.capex.total - (-28_639_888_490)) < 1_000_000  # From actual Excel
    assert len(fm.capex.by_period) == 86
    assert all(x <= 0 for x in fm.capex.by_period)  # All negative


def test_financing() -> None:
    """Test financing data."""
    fm = load_financial_model()

    assert len(fm.financing.loan_drawdown) == 86
    assert len(fm.financing.interest) == 86
    assert len(fm.financing.repayment) == 86
    assert len(fm.financing.balance) == 86


def test_taxes() -> None:
    """Test taxes data."""
    fm = load_financial_model()

    assert len(fm.taxes.vat) == 86
    assert len(fm.taxes.profit_tax) == 86
    assert len(fm.taxes.property_tax) == 86


def test_cashflow() -> None:
    """Test cash flow data."""
    fm = load_financial_model()

    assert len(fm.cashflow.operating) == 86
    assert len(fm.cashflow.investing) == 86
    assert len(fm.cashflow.free) == 86
    # Cashflow values will be populated from actual Excel data


def test_kpi_values() -> None:
    """Test KPI values."""
    fm = load_financial_model()

    # From actual Excel data
    assert abs(fm.kpi.total_cost - (-28_639_888_490)) < 1_000_000
    assert abs(fm.kpi.net_profit - 5_871_157_253) < 1_000_000
    assert 0 < fm.kpi.irr < 1  # IRR should be between 0 and 1
    assert abs(fm.kpi.npv - 2_745_916_544) < 1_000_000  # NPV should be positive
    assert fm.kpi.cash_out > 0
    assert abs(fm.kpi.llcr - 1.2014) < 0.01


def test_get_kpi_summary() -> None:
    """Test KPI summary function."""
    summary = get_kpi_summary()

    assert "npv" in summary
    assert "irr" in summary
    assert "llcr" in summary
    assert "net_profit" in summary
    assert summary["irr"] > 0
    assert summary["npv"] > 0


def test_get_tep_summary() -> None:
    """Test TEP summary function."""
    summary = get_tep_summary()

    assert summary["site_area_ga"] == 2.28
    assert summary["residential_area"] == 130690
    assert summary["commercial_area"] == 1199
    assert "density" in summary


def test_get_cashflow_summary() -> None:
    """Test cashflow summary function."""
    summary = get_cashflow_summary()

    assert "total_fcf" in summary
    assert "total_ocf" in summary
    assert "total_icf" in summary
    assert summary["periods"] == 86
    assert "avg_fcf" in summary
    assert "min_fcf" in summary
    assert "max_fcf" in summary


def test_financial_model_dict_serialization() -> None:
    """Test that FinancialModel can be serialized to dict."""
    fm = load_financial_model()
    fm_dict = fm.dict()

    assert "timeline" in fm_dict
    assert "tep" in fm_dict
    assert "revenue" in fm_dict
    assert "capex" in fm_dict
    assert "financing" in fm_dict
    assert "taxes" in fm_dict
    assert "cashflow" in fm_dict
    assert "kpi" in fm_dict

