# -*- coding: utf-8 -*-
"""
Financial Model Engine - Calibrated to Excel Reference
Calculates CAPEX, Revenue, Cashflow, NPV, IRR, ROI, Payback from input data.
Excel is used ONLY for validation (via validator.py).

Key formulas:
- GFA = site_area_ha * 10000 * FAR
- Sellable area = GFA * structure % * sellable_coef
- Revenue = sellable_res * price_res + sellable_com * price_com
- CAPEX = GFA * (cost_per_m2 + infra_cost_per_m2)
- NPV/IRR calculated with quarterly discount rate from 20% annual
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
from .metrics import calc_npv, calc_irr, calc_roi, calc_payback
from .financing import integrate_financing_into_model


# Default paths
INPUT_DATA_PATH = Path(__file__).parent.parent.parent / "data" / "input_data.json"
OUTPUT_PATH = Path(__file__).parent.parent.parent / "reports" / "financial_model.json"


def load_input_data(path: Optional[Path] = None) -> Dict:
    """Load input data from JSON file."""
    if path is None:
        path = INPUT_DATA_PATH
    
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_geometry(data: Dict) -> Dict[str, float]:
    """
    Calculate all areas and sellable spaces.
    
    Returns:
        Dictionary with site_m2, gfa, res_gfa, com_gfa, soc_gfa,
        sellable_res, sellable_com
    """
    project = data["project"]
    
    # Site area in m2
    site_m2 = project["site_area_ha"] * 10_000
    
    # Gross Floor Area (GFA)
    gfa = site_m2 * project["far"]
    
    # Structure breakdown
    structure = project["structure"]
    res_gfa = gfa * structure["res"]
    com_gfa = gfa * structure["com"]
    soc_gfa = gfa * structure["soc"]
    
    # Sellable areas (apply sellable coefficient)
    sellable_coef = project["sellable_coef"]
    sellable_res = res_gfa * sellable_coef["res"]
    sellable_com = com_gfa * sellable_coef["com"]
    
    return {
        "site_m2": site_m2,
        "gfa": gfa,
        "res_gfa": res_gfa,
        "com_gfa": com_gfa,
        "soc_gfa": soc_gfa,
        "sellable_res": sellable_res,
        "sellable_com": sellable_com
    }


def calculate_totals(data: Dict, geometry: Dict) -> Dict[str, float]:
    """
    Calculate total CAPEX and Revenue.
    
    CAPEX = GFA * (construction_cost + infra_cost)
    Revenue = sellable_res * price_res + sellable_com * price_com
    
    Returns:
        Dictionary with capex_total, revenue_total, net_profit
    """
    economics = data["economics"]
    
    # CAPEX: construction + infrastructure (per GFA)
    gfa = geometry["gfa"]
    construction_cost = gfa * economics["cost_per_m2"]
    infra_cost = gfa * economics["infra_cost_per_m2"]
    capex_total = construction_cost + infra_cost
    
    # Revenue: only from sellable areas
    sellable_res = geometry["sellable_res"]
    sellable_com = geometry["sellable_com"]
    
    price_res = economics["price_per_m2"]["res"]
    price_com = economics["price_per_m2"]["com"]
    
    revenue_res = sellable_res * price_res
    revenue_com = sellable_com * price_com
    revenue_total = revenue_res + revenue_com
    
    # Net profit
    net_profit = revenue_total - capex_total
    
    return {
        "construction_cost": construction_cost,
        "infra_cost": infra_cost,
        "capex_total": capex_total,
        "revenue_res": revenue_res,
        "revenue_com": revenue_com,
        "revenue_total": revenue_total,
        "net_profit": net_profit
    }


def build_quarterly_cashflows(data: Dict, totals: Dict) -> Dict[str, np.ndarray]:
    """
    Build quarterly CAPEX and Revenue series.
    
    Uses explicit distribution arrays from schedule (matching Excel pattern).
    
    Returns:
        Dictionary with capex, revenue, cashflow arrays
    """
    duration_q = data["project"]["duration_q"]
    schedule = data["schedule"]
    
    capex_total = totals["capex_total"]
    revenue_total = totals["revenue_total"]
    
    # Initialize arrays
    capex = np.zeros(duration_q)
    revenue = np.zeros(duration_q)
    
    # CAPEX: distributed according to schedule
    capex_dist = schedule.get("capex_distribution", [])
    for i, weight in enumerate(capex_dist):
        if i < duration_q:
            capex[i] = -capex_total * weight  # Negative for outflow
    
    # Revenue: distributed according to schedule
    revenue_dist = schedule.get("revenue_distribution", [])
    for i, weight in enumerate(revenue_dist):
        if i < duration_q:
            revenue[i] = revenue_total * weight
    
    # Cashflow
    cashflow = revenue + capex
    
    return {
        "capex": capex,
        "revenue": revenue,
        "cashflow": cashflow
    }


def calculate_kpis_with_discount(cashflow: np.ndarray, discount_rate_annual: float) -> Dict:
    """
    Calculate KPIs with proper quarterly discount rate.
    
    Quarterly rate: r_q = (1 + r_annual)^0.25 - 1
    
    Returns:
        Dictionary with npv, irr_quarterly, irr_annual, roi, payback_quarter,
        discount_rate_quarterly
    """
    # Quarterly discount rate
    r_q = (1 + discount_rate_annual) ** 0.25 - 1
    
    # NPV with quarterly discounting
    npv = calc_npv(cashflow.tolist(), r_q)
    
    # IRR (quarterly, then convert to annual)
    irr_q = calc_irr(cashflow.tolist())
    irr_annual = (1 + irr_q) ** 4 - 1 if irr_q > -1 else 0.0
    
    # Discounted cashflow for payback
    discounted_cf = np.array([cf / (1 + r_q) ** i for i, cf in enumerate(cashflow)])
    payback = calc_payback(discounted_cf.tolist())
    
    # ROI
    total_revenue = float(np.sum(cashflow[cashflow > 0]))
    total_capex = float(np.abs(np.sum(cashflow[cashflow < 0])))
    roi = calc_roi(total_revenue, total_capex)
    
    return {
        "npv": npv,
        "irr_quarterly": irr_q,
        "irr_annual": irr_annual,
        "roi": roi,
        "payback_quarter": payback,
        "discount_rate_quarterly": r_q,
        "discount_rate_annual": discount_rate_annual
    }


def print_detailed_log(data: Dict, geometry: Dict, totals: Dict, kpis: Dict) -> None:
    """Print detailed calculation log."""
    print("="*80)
    print("FINANCIAL MODEL ENGINE - DETAILED LOG")
    print("="*80)
    
    # Input parameters
    project = data["project"]
    economics = data["economics"]
    
    print("\n[INPUT] Project Parameters:")
    print(f"  Site Area: {project['site_area_ha']} ha ({geometry['site_m2']:,.0f} m2)")
    print(f"  FAR: {project['far']}")
    print(f"  Structure: Res {project['structure']['res']:.0%}, Com {project['structure']['com']:.0%}, Soc {project['structure']['soc']:.0%}")
    print(f"  Sellable Coef: Res {project['sellable_coef']['res']:.0%}, Com {project['sellable_coef']['com']:.0%}")
    print(f"  Infra Ratio: {project['infra_ratio_area']:.0%}")
    print(f"  Duration: {project['duration_q']} quarters")
    
    print("\n[INPUT] Economics:")
    print(f"  Price Res: {economics['price_per_m2']['res']:,} RUB/m2")
    print(f"  Price Com: {economics['price_per_m2']['com']:,} RUB/m2")
    print(f"  Cost Build: {economics['cost_per_m2']:,} RUB/m2")
    print(f"  Cost Infra: {economics['infra_cost_per_m2']:,} RUB/m2")
    print(f"  Discount Rate: {economics['discount_rate_annual']:.0%} annual")
    
    # Calculated geometry
    print("\n[CALC] Geometry:")
    print(f"  GFA Total: {geometry['gfa']:,.0f} m2")
    print(f"    Residential: {geometry['res_gfa']:,.0f} m2")
    print(f"    Commercial: {geometry['com_gfa']:,.0f} m2")
    print(f"    Social: {geometry['soc_gfa']:,.0f} m2")
    print(f"  Sellable:")
    print(f"    Residential: {geometry['sellable_res']:,.0f} m2")
    print(f"    Commercial: {geometry['sellable_com']:,.0f} m2")
    
    # Calculated totals
    print("\n[CALC] Totals:")
    print(f"  CAPEX Total: {totals['capex_total']:,.0f} RUB ({totals['capex_total']/1e9:.2f} bn)")
    print(f"    Construction: {totals['construction_cost']:,.0f} RUB")
    print(f"    Infrastructure: {totals['infra_cost']:,.0f} RUB")
    print(f"  Revenue Total: {totals['revenue_total']:,.0f} RUB ({totals['revenue_total']/1e9:.2f} bn)")
    print(f"    Residential: {totals['revenue_res']:,.0f} RUB")
    print(f"    Commercial: {totals['revenue_com']:,.0f} RUB")
    print(f"  Net Profit: {totals['net_profit']:,.0f} RUB ({totals['net_profit']/1e9:.2f} bn)")
    
    # Sanity checks
    print("\n[SANITY] Unit Economics:")
    print(f"  Revenue / Sellable Res: {totals['revenue_res'] / geometry['sellable_res']:,.0f} RUB/m2")
    print(f"  Revenue / Sellable Com: {totals['revenue_com'] / geometry['sellable_com']:,.0f} RUB/m2")
    print(f"  Cost / GFA: {totals['capex_total'] / geometry['gfa']:,.0f} RUB/m2")
    
    # KPIs
    print("\n[KPI] Financial Metrics:")
    print(f"  NPV: {kpis['npv']:,.0f} RUB ({kpis['npv']/1e9:.2f} bn)")
    print(f"  IRR (quarterly): {kpis['irr_quarterly']:.4f} ({kpis['irr_quarterly']*100:.2f}%)")
    print(f"  IRR (annual): {kpis['irr_annual']:.4f} ({kpis['irr_annual']*100:.2f}%)")
    print(f"  ROI: {kpis['roi']:.2%}")
    print(f"  Payback: Q{kpis['payback_quarter']}")
    print(f"  Discount Rate (quarterly): {kpis['discount_rate_quarterly']:.4f}")
    
    print("="*80)


def calibrate_to_reference(data: Dict, geometry: Dict, totals: Dict) -> None:
    """
    Calibration mode: suggest input_data.json adjustments to match Excel reference.
    Does NOT modify formulas, only suggests parameter changes.
    """
    if not data.get("calibration", {}).get("enabled", False):
        return
    
    calibration = data["calibration"]
    target_capex = calibration["target_capex"]
    target_revenue = calibration["target_revenue"]
    
    actual_capex = totals["capex_total"]  # Already positive
    actual_revenue = totals["revenue_total"]
    
    delta_capex_pct = (actual_capex - abs(target_capex)) / abs(target_capex) * 100
    delta_revenue_pct = (actual_revenue - target_revenue) / target_revenue * 100
    
    print("\n" + "="*80)
    print("CALIBRATION MODE")
    print("="*80)
    
    print("\n[TARGET] Excel Reference Values:")
    print(f"  CAPEX: {target_capex:,.0f} RUB ({abs(target_capex)/1e9:.2f} bn)")
    print(f"  Revenue: {target_revenue:,.0f} RUB ({target_revenue/1e9:.2f} bn)")
    print(f"  NPV: {calibration['target_npv']:,.0f} RUB")
    print(f"  IRR: {calibration['target_irr_annual']:.2%}")
    print(f"  Payback: Q{calibration['target_payback_q']}")
    
    print("\n[ACTUAL] Calculated Values:")
    print(f"  CAPEX: {actual_capex:,.0f} RUB (Delta: {delta_capex_pct:+.2f}%)")
    print(f"  Revenue: {actual_revenue:,.0f} RUB (Delta: {delta_revenue_pct:+.2f}%)")
    
    # Check if within tolerance
    capex_ok = abs(delta_capex_pct) <= 1.0
    revenue_ok = abs(delta_revenue_pct) <= 1.0
    
    print("\n[STATUS]")
    print(f"  CAPEX: {'[PASS]' if capex_ok else '[FAIL]'} ({abs(delta_capex_pct):.2f}% vs 1.0% tolerance)")
    print(f"  Revenue: {'[PASS]' if revenue_ok else '[FAIL]'} ({abs(delta_revenue_pct):.2f}% vs 1.0% tolerance)")
    
    if not capex_ok or not revenue_ok:
        print("\n[SUGGESTIONS] Adjust input_data.json parameters:")
        
        if not revenue_ok:
            # Suggest price adjustment
            economics = data["economics"]
            sellable_res = geometry["sellable_res"]
            sellable_com = geometry["sellable_com"]
            
            # Assuming commercial is small, adjust residential price
            price_res_current = economics["price_per_m2"]["res"]
            price_com_current = economics["price_per_m2"]["com"]
            
            # Calculate required residential price
            revenue_com_target = sellable_com * price_com_current
            revenue_res_target = target_revenue - revenue_com_target
            price_res_new = revenue_res_target / sellable_res
            
            print(f"\n  1. Revenue Adjustment:")
            print(f"     Current: price_res = {price_res_current:,} RUB/m2")
            print(f"     Suggested: price_res = {price_res_new:,.0f} RUB/m2")
            print(f"     Change: {(price_res_new/price_res_current - 1)*100:+.2f}%")
        
        if not capex_ok:
            # Suggest cost adjustment
            economics = data["economics"]
            gfa = geometry["gfa"]
            
            cost_current = economics["cost_per_m2"]
            infra_cost_current = economics["infra_cost_per_m2"]
            
            # Calculate required total cost per m2
            total_cost_new = abs(target_capex) / gfa
            
            # Keep infra cost, adjust construction cost
            cost_new = total_cost_new - infra_cost_current
            
            print(f"\n  2. CAPEX Adjustment:")
            print(f"     Current: cost_per_m2 = {cost_current:,} RUB/m2")
            print(f"     Suggested: cost_per_m2 = {cost_new:,.0f} RUB/m2")
            print(f"     Change: {(cost_new/cost_current - 1)*100:+.2f}%")
            print(f"     (keeping infra_cost_per_m2 = {infra_cost_current:,})")
    
    print("="*80 + "\n")


def run_full_model(input_data: Optional[Dict] = None, input_path: Optional[Path] = None) -> Dict:
    """
    Run full financial model calculation from scratch.
    
    Returns:
        Complete financial model results
    """
    # Load input data
    if input_data is None:
        input_data = load_input_data(input_path)
    
    # Step 1: Calculate geometry
    geometry = calculate_geometry(input_data)
    
    # Step 2: Calculate totals
    totals = calculate_totals(input_data, geometry)
    
    # Step 3: Build quarterly cashflows
    series = build_quarterly_cashflows(input_data, totals)
    
    # Step 3.5: Integrate financing (loan, taxes, VAT)
    financing_enabled = input_data.get("financing", {}).get("enabled", False)
    
    if financing_enabled:
        financing_params = input_data.get("financing", {})
        financing_result = integrate_financing_into_model(
            series["capex"],
            series["revenue"],
            loan_share=financing_params.get("loan_share", 0.70),
            loan_rate_annual=financing_params.get("loan_rate_annual", 0.12),
            vat_rate=financing_params.get("vat_rate", 0.20),
            profit_tax_rate=financing_params.get("profit_tax_rate", 0.20),
            construction_end_q=financing_params.get("construction_end_q", 12)
        )
        
        # Use net cashflow for KPI calculation
        cashflow_for_kpi = np.array(financing_result["cashflow"]["net_cf"])
    else:
        financing_result = None
        cashflow_for_kpi = series["cashflow"]
    
    # Step 4: Calculate KPIs
    discount_rate = input_data["economics"]["discount_rate_annual"]
    kpis = calculate_kpis_with_discount(cashflow_for_kpi, discount_rate)
    
    # Print detailed log
    print_detailed_log(input_data, geometry, totals, kpis)
    
    # Calibration mode (if enabled)
    calibrate_to_reference(input_data, geometry, totals)
    
    # Build result
    result = {
        "meta": {
            "project_name": input_data["project"]["name"],
            "site_area_ha": input_data["project"]["site_area_ha"],
            "duration_quarters": input_data["project"]["duration_q"],
            "discount_rate_annual": discount_rate,
            "financing_enabled": financing_enabled
        },
        "geometry": {
            "site_m2": geometry["site_m2"],
            "gfa": geometry["gfa"],
            "res_gfa": geometry["res_gfa"],
            "com_gfa": geometry["com_gfa"],
            "soc_gfa": geometry["soc_gfa"],
            "sellable_res": geometry["sellable_res"],
            "sellable_com": geometry["sellable_com"]
        },
        "series": {
            "capex": series["capex"].tolist(),
            "revenue": series["revenue"].tolist(),
            "cashflow": series["cashflow"].tolist()
        },
        "kpi": {
            "npv": float(kpis["npv"]),
            "irr_quarterly": float(kpis["irr_quarterly"]),
            "irr_annual": float(kpis["irr_annual"]),
            "roi": float(kpis["roi"]),
            "payback_quarter": int(kpis["payback_quarter"])
        },
        "sums": {
            "capex": float(-totals["capex_total"]),  # Negative for consistency
            "revenue": float(totals["revenue_total"]),
            "net_profit": float(totals["net_profit"])
        }
    }
    
    # Add financing details if enabled
    if financing_enabled and financing_result:
        result["financing"] = financing_result["financing"]
        result["taxes"] = financing_result["taxes"]
        result["cashflow_net"] = financing_result["cashflow"]
    
    return result


def run_financial_model(data: Dict) -> Dict:
    """Legacy compatibility alias for run_full_model."""
    return run_full_model(input_data=data)

def export_model(result: Dict, output_path: Optional[Path] = None) -> None:
    """Export financial model results to JSON file."""
    if output_path is None:
        output_path = OUTPUT_PATH
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"[EXPORT] Exported to: {output_path}")


def main():
    """Main execution function"""
    try:
        result = run_full_model()
        export_model(result)
        
        print("\n[SUCCESS] Financial model calculated and exported\n")
        
        return result
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
