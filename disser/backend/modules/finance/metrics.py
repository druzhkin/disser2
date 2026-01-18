# -*- coding: utf-8 -*-
"""
Financial Metrics Calculations
NPV, IRR, ROI, Payback calculation functions.
"""

import numpy as np
from typing import List, Optional


def calc_npv(cashflow: List[float], discount_rate_quarterly: float) -> float:
    """
    Calculate Net Present Value (NPV).
    
    Args:
        cashflow: List of quarterly cash flows
        discount_rate_quarterly: Quarterly discount rate (e.g., 0.046 for ~20% annual)
    
    Returns:
        NPV value
    """
    npv = 0.0
    for t, cf in enumerate(cashflow):
        npv += cf / ((1 + discount_rate_quarterly) ** t)
    return npv


def calc_irr(cashflow: List[float]) -> float:
    """
    Calculate Internal Rate of Return (IRR).
    Uses numpy_financial.irr if available, otherwise uses scipy.optimize.
    
    Args:
        cashflow: List of quarterly cash flows
    
    Returns:
        Annual IRR (e.g., 0.15 for 15%)
    """
    try:
        import numpy_financial as npf
        
        # Calculate quarterly IRR
        irr_quarterly = npf.irr(cashflow)
        
        if irr_quarterly is None or np.isnan(irr_quarterly):
            return 0.0
        
        # Convert to annual
        irr_annual = (1 + irr_quarterly) ** 4 - 1
        return float(irr_annual)
        
    except ImportError:
        # Fallback: use scipy
        try:
            from scipy.optimize import brentq
            
            def npv_at_rate(r):
                return sum(cf / (1 + r) ** i for i, cf in enumerate(cashflow))
            
            try:
                irr_quarterly = brentq(npv_at_rate, -0.99, 10.0)
                irr_annual = (1 + irr_quarterly) ** 4 - 1
                return float(irr_annual)
            except:
                return 0.0
                
        except ImportError:
            # No dependencies available
            return 0.0


def calc_roi(total_revenue: float, total_capex: float) -> float:
    """
    Calculate Return on Investment (ROI).
    
    Args:
        total_revenue: Total revenue
        total_capex: Total CAPEX (positive value)
    
    Returns:
        ROI as decimal (e.g., 0.25 for 25%)
    """
    if total_capex == 0:
        return 0.0
    
    return (total_revenue - total_capex) / total_capex


def calc_payback(discounted_cashflow: List[float]) -> int:
    """
    Calculate payback period (quarter when cumulative NPV becomes positive).
    
    Args:
        discounted_cashflow: List of discounted quarterly cash flows
    
    Returns:
        Payback quarter (0-indexed), or -1 if never positive
    """
    cumulative = 0.0
    
    for quarter, cf in enumerate(discounted_cashflow):
        cumulative += cf
        if cumulative >= 0:
            return quarter
    
    return -1  # Never pays back


def calc_cumulative_npv(discounted_cashflow: List[float]) -> List[float]:
    """
    Calculate cumulative NPV at each quarter.
    
    Args:
        discounted_cashflow: List of discounted quarterly cash flows
    
    Returns:
        List of cumulative NPV values
    """
    cumulative = []
    total = 0.0
    
    for cf in discounted_cashflow:
        total += cf
        cumulative.append(total)
    
    return cumulative


def calc_discount_factor(discount_rate_annual: float, period: int, periods_per_year: int = 4) -> float:
    """
    Calculate discount factor for a specific period.
    
    Args:
        discount_rate_annual: Annual discount rate (e.g., 0.20 for 20%)
        period: Period number (0-indexed)
        periods_per_year: Number of periods per year (default 4 for quarters)
    
    Returns:
        Discount factor
    """
    rate_per_period = (1 + discount_rate_annual) ** (1 / periods_per_year) - 1
    return 1 / ((1 + rate_per_period) ** period)


if __name__ == "__main__":
    # Test metrics
    test_cashflow = [
        -1000000,  # Q0: Investment
        -500000,   # Q1: More investment
        100000,    # Q2: Start revenue
        200000,    # Q3
        300000,    # Q4
        400000,    # Q5
        500000,    # Q6
        500000,    # Q7
    ]
    
    r_annual = 0.20
    r_q = (1 + r_annual) ** 0.25 - 1
    
    print("Testing metrics...")
    print(f"Cashflow: {test_cashflow}")
    print()
    
    npv = calc_npv(test_cashflow, r_q)
    print(f"NPV: {npv:,.0f}")
    
    irr = calc_irr(test_cashflow)
    print(f"IRR: {irr:.2%}")
    
    total_rev = sum(cf for cf in test_cashflow if cf > 0)
    total_cap = abs(sum(cf for cf in test_cashflow if cf < 0))
    roi = calc_roi(total_rev, total_cap)
    print(f"ROI: {roi:.2%}")
    
    discounted = [cf * calc_discount_factor(r_annual, i) for i, cf in enumerate(test_cashflow)]
    payback = calc_payback(discounted)
    print(f"Payback: Q{payback}")
    
    print("\n[SUCCESS] Metrics test complete")
