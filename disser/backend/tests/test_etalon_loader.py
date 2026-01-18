"""Tests for etalon_loader module."""

import pytest

from backend.core.etalon_loader import (
    calculate_etalon_npv,
    get_etalon_summary,
    get_quarterly_cashflow,
    load_etalon_data,
)


def test_load_etalon_data() -> None:
    """Test loading etalon data from JSON."""
    data = load_etalon_data()

    assert data is not None
    assert "quarters" in data
    assert "parameters" in data
    assert "summary" in data
    assert len(data["quarters"]) == 10
    assert len(data["parameters"]) == 5


def test_etalon_data_quarters() -> None:
    """Test etalon data quarters."""
    data = load_etalon_data()

    quarters = data["quarters"]
    assert quarters[0] == "Q1 2024"
    assert quarters[-1] == "Q2 2026"
    assert len(quarters) == 10


def test_etalon_data_parameters() -> None:
    """Test etalon data parameters."""
    data = load_etalon_data()

    params = data["parameters"]
    assert "capex" in params
    assert "revenue" in params
    assert "tax" in params
    assert "opex" in params
    assert "fcf" in params

    # Check CAPEX
    assert params["capex"]["total"] == -5700000
    assert len(params["capex"]["values"]) == 10

    # Check Revenue
    assert params["revenue"]["total"] == 12400000
    assert params["revenue"]["values"][0] == 0  # No revenue in Q1-Q2 2024
    assert params["revenue"]["values"][2] == 500000  # Revenue starts in Q3 2024

    # Check FCF
    assert params["fcf"]["total"] == 10005000
    assert params["fcf"]["values"][-1] == 2570000


def test_get_quarterly_cashflow() -> None:
    """Test getting quarterly cashflow."""
    fcf = get_quarterly_cashflow()

    assert isinstance(fcf, list)
    assert len(fcf) == 10
    assert fcf[0] == -1050000
    assert fcf[-1] == 2570000
    assert sum(fcf) == 10005000


def test_calculate_etalon_npv() -> None:
    """Test NPV calculation."""
    # Test with 12% discount rate (default)
    npv = calculate_etalon_npv(0.12)

    assert isinstance(npv, float)
    assert npv > 0  # Should be positive with these cashflows

    # Test with 0% discount rate
    npv_zero = calculate_etalon_npv(0.0)
    assert npv_zero == 10005000  # Should be just the sum of FCF

    # Test with 20% discount rate
    npv_high = calculate_etalon_npv(0.20)
    assert npv_high < npv  # Higher discount rate should give lower NPV


def test_get_etalon_summary() -> None:
    """Test getting etalon summary."""
    summary = get_etalon_summary()

    assert summary["total_capex"] == -5700000
    assert summary["total_revenue"] == 12400000
    assert summary["total_fcf"] == 10005000
    assert summary["periods"] == 10
    assert summary["start_date"] == "Q1 2024"
    assert summary["end_date"] == "Q2 2026"

