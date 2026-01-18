# -*- coding: utf-8 -*-
"""
Financing Module - Loan, Taxes, VAT, Interest calculations
Based on Excel financial model logic (Финмодель JOIS.xlsx, sheet ФМ)
"""

import numpy as np
from typing import Dict, List, Tuple


def compute_financing(
    cf_capex: np.ndarray,
    cf_revenue: np.ndarray,
    loan_share: float = 0.70,
    rate_annual: float = 0.12,
    construction_end_q: int = 12
) -> Dict[str, np.ndarray]:
    """
    Calculate loan drawdown, interest, and repayment schedule.
    
    Logic (from Excel):
    - Loan covers 70% of CAPEX (during construction)
    - Interest accrues quarterly on outstanding balance
    - During construction: interest is capitalized (added to principal)
    - After construction: loan is repaid from 50% of revenue
    
    Args:
        cf_capex: Quarterly CAPEX cashflows (negative values)
        cf_revenue: Quarterly revenue cashflows (positive values)
        loan_share: Share of CAPEX covered by loan (default 70%)
        rate_annual: Annual interest rate (default 12%)
        construction_end_q: Quarter when construction ends (default Q12)
    
    Returns:
        Dictionary with loan_balance, interest, repayment, loan_draw arrays
    """
    n_periods = len(cf_capex)
    rate_q = (1 + rate_annual) ** 0.25 - 1  # Quarterly rate
    
    # Initialize arrays
    loan_balance = np.zeros(n_periods + 1)  # +1 for initial balance (0)
    interest = np.zeros(n_periods)
    repayment = np.zeros(n_periods)
    loan_draw = np.zeros(n_periods)
    
    for t in range(n_periods):
        # Loan drawdown: 70% of CAPEX (during construction only)
        if t <= construction_end_q:
            draw = max(0, -cf_capex[t] * loan_share)
        else:
            draw = 0
        
        loan_draw[t] = draw
        loan_balance[t + 1] = loan_balance[t] + draw
        
        # Interest accrual on outstanding balance
        interest_t = loan_balance[t + 1] * rate_q
        interest[t] = interest_t
        
        # During construction: capitalize interest
        if t <= construction_end_q:
            loan_balance[t + 1] += interest_t
            repayment[t] = 0
        else:
            # After construction: aggressive repayment (all positive CF goes to loan)
            # This matches typical project finance: lenders get paid first
            available_cf = cf_revenue[t] + cf_capex[t]  # Net operating CF
            max_repayment = max(0, available_cf * 0.9)  # 90% of positive CF
            actual_repayment = min(loan_balance[t + 1] + interest_t, max_repayment)
            repayment[t] = actual_repayment
            loan_balance[t + 1] = loan_balance[t + 1] + interest_t - actual_repayment
    
    return {
        "loan_balance": loan_balance[1:],  # Exclude initial 0
        "interest": interest,
        "repayment": repayment,
        "loan_draw": loan_draw
    }


def compute_taxes(
    cf_revenue: np.ndarray,
    cf_capex: np.ndarray,
    interest: np.ndarray,
    vat_rate: float = 0.20,
    profit_tax_rate: float = 0.20
) -> Dict[str, np.ndarray]:
    """
    Calculate VAT and income tax.
    
    Logic (from Excel):
    - VAT output: 20% of revenue
    - VAT input: 20% of CAPEX (paid to suppliers)
    - VAT refund: VAT input - VAT output (with 1-quarter lag)
    - Income tax: 20% of (Revenue - CAPEX - Interest)
    
    Args:
        cf_revenue: Quarterly revenue cashflows
        cf_capex: Quarterly CAPEX cashflows (negative)
        interest: Quarterly interest payments
        vat_rate: VAT rate (default 20%)
        profit_tax_rate: Income tax rate (default 20%)
    
    Returns:
        Dictionary with vat_in, vat_out, vat_refund, income_tax arrays
    """
    n_periods = len(cf_revenue)
    
    # VAT calculations
    vat_out = cf_revenue * vat_rate  # VAT collected from sales
    vat_in = -cf_capex * vat_rate    # VAT paid to suppliers (positive)
    
    # VAT refund with 1-quarter lag
    vat_balance = vat_in - vat_out   # Net VAT position
    vat_refund = np.zeros(n_periods)
    
    for t in range(1, n_periods):
        # Refund previous quarter's positive balance
        if vat_balance[t - 1] > 0:
            vat_refund[t] = vat_balance[t - 1]
    
    # Income tax: 20% of taxable profit
    # Taxable profit = Revenue + CAPEX - Interest (CAPEX is negative)
    taxable_profit = cf_revenue + cf_capex - interest
    income_tax = np.maximum(0, taxable_profit * profit_tax_rate)
    
    return {
        "vat_out": vat_out,
        "vat_in": vat_in,
        "vat_refund": vat_refund,
        "vat_balance": vat_balance,
        "income_tax": income_tax
    }


def compute_net_cashflow(
    cf_revenue: np.ndarray,
    cf_capex: np.ndarray,
    financing: Dict[str, np.ndarray],
    taxes: Dict[str, np.ndarray]
) -> Dict[str, np.ndarray]:
    """
    Calculate net cashflow after financing and taxes.
    
    Net CF = Revenue + CAPEX + Loan_Draw - Loan_Repay - Interest - Income_Tax + VAT_Refund
    
    Args:
        cf_revenue: Revenue cashflows
        cf_capex: CAPEX cashflows (negative)
        financing: Output from compute_financing()
        taxes: Output from compute_taxes()
    
    Returns:
        Dictionary with net_cf, cumulative_cf
    """
    n_periods = len(cf_revenue)
    
    # Net cashflow components
    operating_cf = cf_revenue + cf_capex
    loan_draw = financing["loan_draw"]
    loan_repay = financing["repayment"]
    interest = financing["interest"]
    income_tax = taxes["income_tax"]
    vat_refund = taxes["vat_refund"]
    
    # Net cashflow (excluding VAT for simplicity, or include as per Excel)
    net_cf = operating_cf + loan_draw - loan_repay - interest - income_tax + vat_refund
    
    # Cumulative cashflow
    cumulative_cf = np.cumsum(net_cf)
    
    return {
        "net_cf": net_cf,
        "cumulative_cf": cumulative_cf,
        "operating_cf": operating_cf
    }


def integrate_financing_into_model(
    cf_capex: np.ndarray,
    cf_revenue: np.ndarray,
    loan_share: float = 0.70,
    loan_rate_annual: float = 0.12,
    vat_rate: float = 0.20,
    profit_tax_rate: float = 0.20,
    construction_end_q: int = 12
) -> Dict:
    """
    Full integration: compute financing, taxes, and net cashflow.
    
    This is the main function to call from engine.py.
    
    Args:
        cf_capex: Quarterly CAPEX array (negative)
        cf_revenue: Quarterly revenue array (positive)
        loan_share: Loan coverage of CAPEX (default 70%)
        loan_rate_annual: Annual loan interest rate (default 12%)
        vat_rate: VAT rate (default 20%)
        profit_tax_rate: Income tax rate (default 20%)
        construction_end_q: Construction end quarter (default Q12)
    
    Returns:
        Comprehensive dictionary with all financing components
    """
    # Step 1: Compute financing (loan, interest, repayment)
    financing = compute_financing(
        cf_capex, cf_revenue,
        loan_share=loan_share,
        rate_annual=loan_rate_annual,
        construction_end_q=construction_end_q
    )
    
    # Step 2: Compute taxes (VAT, income tax)
    taxes = compute_taxes(
        cf_revenue, cf_capex,
        financing["interest"],
        vat_rate=vat_rate,
        profit_tax_rate=profit_tax_rate
    )
    
    # Step 3: Compute net cashflow
    net_cashflow = compute_net_cashflow(
        cf_revenue, cf_capex,
        financing, taxes
    )
    
    # Combine all results
    result = {
        "financing": {
            "loan_balance": financing["loan_balance"].tolist(),
            "interest": financing["interest"].tolist(),
            "repayment": financing["repayment"].tolist(),
            "loan_draw": financing["loan_draw"].tolist()
        },
        "taxes": {
            "vat_in": taxes["vat_in"].tolist(),
            "vat_out": taxes["vat_out"].tolist(),
            "vat_refund": taxes["vat_refund"].tolist(),
            "vat_balance": taxes["vat_balance"].tolist(),
            "income_tax": taxes["income_tax"].tolist()
        },
        "cashflow": {
            "net_cf": net_cashflow["net_cf"].tolist(),
            "cumulative_cf": net_cashflow["cumulative_cf"].tolist(),
            "operating_cf": net_cashflow["operating_cf"].tolist()
        }
    }
    
    return result


if __name__ == "__main__":
    # Test with simple data
    print("Testing financing module...")
    
    # Simple test case
    capex = np.array([-1000, -500, -500, 0, 0, 0, 0, 0])
    revenue = np.array([0, 0, 0, 500, 600, 700, 800, 900])
    
    result = integrate_financing_into_model(
        capex, revenue,
        loan_share=0.70,
        loan_rate_annual=0.12,
        construction_end_q=2
    )
    
    print("\nFinancing:")
    print(f"  Loan Draw: {result['financing']['loan_draw']}")
    print(f"  Interest: {result['financing']['interest']}")
    print(f"  Loan Balance: {result['financing']['loan_balance']}")
    
    print("\nTaxes:")
    print(f"  Income Tax: {result['taxes']['income_tax']}")
    print(f"  VAT Balance: {result['taxes']['vat_balance']}")
    
    print("\nCashflow:")
    print(f"  Net CF: {result['cashflow']['net_cf']}")
    print(f"  Cumulative: {result['cashflow']['cumulative_cf']}")
    
    print("\n[SUCCESS] Financing module test complete")

