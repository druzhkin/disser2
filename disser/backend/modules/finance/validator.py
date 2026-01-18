# -*- coding: utf-8 -*-
"""
Financial Model Validator
Compares backend calculations with Excel reference data.
Tolerance: ±1% for totals, ±0.05 p.p. for IRR.
"""

import json
from pathlib import Path
from typing import Dict, Optional
from .xlsx_to_finmodel import parse_finmodel


def load_excel_reference(xlsx_path: Optional[str] = None) -> Dict:
    """
    Load reference data from Excel.
    
    Args:
        xlsx_path: Path to Excel file. If None, uses default from xlsx_to_finmodel.
    
    Returns:
        Dictionary with Excel reference data
    """
    parsed = parse_finmodel(xlsx_path)
    
    # parse_finmodel returns flat dict: {capex: [...], revenue: [...], net_profit: [...], npv: value}
    capex_series = parsed.get("capex", [])
    revenue_series = parsed.get("revenue", [])
    net_profit_series = parsed.get("net_profit", [])
    npv_value = parsed.get("npv", 0)
    
    # Calculate sums
    capex_sum = sum(capex_series) if isinstance(capex_series, list) else capex_series
    revenue_sum = sum(revenue_series) if isinstance(revenue_series, list) else revenue_series
    net_profit_sum = sum(net_profit_series) if isinstance(net_profit_series, list) else net_profit_series
    
    return {
        "capex": capex_sum,
        "revenue": revenue_sum,
        "net_profit": net_profit_sum,
        "npv": npv_value,
        "irr": 0.0,  # IRR not available from xlsx parser
        "series": {
            "capex": capex_series,
            "revenue": revenue_series,
            "net_profit": net_profit_series
        }
    }


def calculate_delta(actual: float, expected: float) -> float:
    """
    Calculate relative difference (percentage).
    
    Args:
        actual: Actual (calculated) value
        expected: Expected (reference) value
    
    Returns:
        Relative difference as percentage (e.g., 0.05 for 5%)
    """
    if expected == 0:
        return 0.0 if actual == 0 else 100.0
    
    return abs((actual - expected) / expected)


def validate_against_excel(calculated: Dict, xlsx_path: Optional[str] = None) -> Dict:
    """
    Validate backend calculations against Excel reference.
    
    Args:
        calculated: Backend calculation results (from engine.run_full_model)
        xlsx_path: Path to Excel file for reference
    
    Returns:
        Validation report dictionary
    """
    print("="*80)
    print("VALIDATING AGAINST EXCEL REFERENCE")
    print("="*80)
    
    # Load Excel reference
    print("Loading Excel reference...")
    excel_ref = load_excel_reference(xlsx_path)
    
    # Extract calculated values
    calc_capex = calculated["sums"]["capex"]
    calc_revenue = calculated["sums"]["revenue"]
    calc_net_profit = calculated["sums"]["net_profit"]
    calc_npv = calculated["kpi"]["npv"]
    calc_irr = calculated["kpi"].get("irr_annual", calculated["kpi"].get("irr", 0))
    
    # Extract Excel reference values
    ref_capex = excel_ref["capex"]
    ref_revenue = excel_ref["revenue"]
    ref_net_profit = excel_ref["net_profit"]
    ref_npv = excel_ref["npv"]
    ref_irr = excel_ref.get("irr", 0.145)  # Default to 14.5% if not available
    
    # Calculate deltas
    delta_capex = calculate_delta(calc_capex, ref_capex)
    delta_revenue = calculate_delta(calc_revenue, ref_revenue)
    delta_net_profit = calculate_delta(calc_net_profit, ref_net_profit)
    delta_npv = calculate_delta(calc_npv, ref_npv)
    delta_irr = abs(calc_irr - ref_irr)  # Absolute difference for IRR
    
    # Check tolerances
    capex_pass = delta_capex <= 0.01  # ±1%
    revenue_pass = delta_revenue <= 0.01  # ±1%
    net_profit_pass = delta_net_profit <= 0.01  # ±1%
    npv_pass = delta_npv <= 0.01  # ±1%
    irr_pass = delta_irr <= 0.0005  # ±0.05 p.p.
    
    # Print results
    print()
    print("COMPARISON RESULTS:")
    print()
    
    def print_metric(name, calc, ref, delta, passed, unit="RUB"):
        status = "[PASS]" if passed else "[FAIL]"
        if unit == "%":
            delta_str = f"{delta*100:.3f} p.p."
        else:
            delta_str = f"{delta*100:.2f}%"
        print(f"{name:15} | Calc: {calc:15,.0f} {unit} | Excel: {ref:15,.0f} {unit} | Delta: {delta_str:10} | {status}")
    
    print_metric("CAPEX", calc_capex, ref_capex, delta_capex, capex_pass)
    print_metric("Revenue", calc_revenue, ref_revenue, delta_revenue, revenue_pass)
    print_metric("Net Profit", calc_net_profit, ref_net_profit, delta_net_profit, net_profit_pass)
    print_metric("NPV", calc_npv, ref_npv, delta_npv, npv_pass)
    print_metric("IRR", calc_irr*100, ref_irr*100, delta_irr, irr_pass, unit="%")
    
    # Overall result
    all_passed = all([capex_pass, revenue_pass, net_profit_pass, npv_pass, irr_pass])
    
    print()
    print("="*80)
    if all_passed:
        print("[SUCCESS] VALIDATION PASSED - Backend matches Excel (+-1%)")
    else:
        print("[FAIL] VALIDATION FAILED - Some metrics exceed tolerance")
    print("="*80)
    
    # Build report
    report = {
        "status": "PASS" if all_passed else "FAIL",
        "metrics": {
            "capex": {
                "calculated": calc_capex,
                "reference": ref_capex,
                "delta_pct": delta_capex * 100,
                "passed": capex_pass
            },
            "revenue": {
                "calculated": calc_revenue,
                "reference": ref_revenue,
                "delta_pct": delta_revenue * 100,
                "passed": revenue_pass
            },
            "net_profit": {
                "calculated": calc_net_profit,
                "reference": ref_net_profit,
                "delta_pct": delta_net_profit * 100,
                "passed": net_profit_pass
            },
            "npv": {
                "calculated": calc_npv,
                "reference": ref_npv,
                "delta_pct": delta_npv * 100,
                "passed": npv_pass
            },
            "irr": {
                "calculated": calc_irr,
                "reference": ref_irr,
                "delta_pp": delta_irr * 100,
                "passed": irr_pass
            }
        }
    }
    
    return report


def export_validation_report(report: Dict, output_path: Optional[Path] = None) -> None:
    """
    Export validation report to JSON file.
    
    Args:
        report: Validation report from validate_against_excel()
        output_path: Output file path
    """
    if output_path is None:
        output_path = Path(__file__).parent.parent / "reports" / "validation_report.json"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n[EXPORT] Validation report exported to: {output_path}")


def compare_with_excel(calculated_model: Dict) -> Dict:
    """
    Compare calculated financial model with Excel reference.
    
    Args:
        calculated_model: Output from run_full_model()
    
    Returns:
        Validation report with status and differences
    """
    try:
        excel_ref = load_excel_reference()
        report = validate_against_excel(calculated_model, excel_ref)
        return report
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "excel_available": False
        }


if __name__ == "__main__":
    # Test validator
    print("Testing validator...")
    print()
    
    try:
        # Load calculated model
        from .engine import run_full_model
        
        calculated = run_full_model()
        
        # Validate
        report = validate_against_excel(calculated)
        
        # Export report
        export_validation_report(report)
        
        print("\n[SUCCESS] Validation complete")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
