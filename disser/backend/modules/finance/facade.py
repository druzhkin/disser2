# -*- coding: utf-8 -*-
"""
Financial Model Facade
Entry point for all financial calculations.
Transforms frontend payloads into engine input and returns formatted responses.
"""

from typing import Dict, Any
from .engine import run_full_model, load_input_data


def transform_payload_to_engine_input(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform frontend API payload into engine input format.
    
    Args:
        payload: API request payload from frontend
    
    Returns:
        Dictionary compatible with engine.run_full_model()
    """
    # Extract site data
    site = payload.get("site", {})
    structure = payload.get("structure", {})
    prices = payload.get("prices", {})
    costs = payload.get("costs", {})
    timeline = payload.get("timeline", {})
    
    # Extract land area and density
    land_area_ga = payload.get("land_area_ga", site.get("areaGa", 9.5))
    density_m2_per_ga = payload.get("density_m2_per_ga", site.get("densityM2PerHa", 18000))
    
    # Calculate GFA
    gfa = land_area_ga * density_m2_per_ga
    
    # Extract structure mix (residential, commercial, social)
    # Default to 75% residential, 15% commercial, 10% social
    residential_share = structure.get("residentialShare", 0.75)
    commercial_share = structure.get("commercialShare", 0.15)
    social_share = structure.get("socialShare", 0.10)
    
    # Calculate build density (GFA / land_area in m²)
    land_area_m2 = land_area_ga * 10_000
    build_density = gfa / land_area_m2
    
    # Extract prices
    sale_price_residential = prices.get("resiPrice", 150000)
    sale_price_commercial = prices.get("commPriceShell", 180000)
    
    # Extract costs
    construction_cost = costs.get("smpHousingRubM2", 75000)
    infra_cost_per_m2 = costs.get("infraCostPerM2", 15000)
    
    # Extract timeline
    duration_quarters = timeline.get("horizon_quarters", 18)
    discount_rate_annual = timeline.get("discount_rate_annual", 0.20)
    
    # Build engine input
    engine_input = {
        "project": {
            "name": site.get("name", "Unknown Project"),
            "site_area_ha": land_area_ga,
            "build_density": build_density,
            "structure": {
                "residential_share": residential_share,
                "commercial_share": commercial_share,
                "social_share": social_share
            },
            "infrastructure": {
                "ratio": 0.12,  # Default infrastructure ratio
                "capex_share": 0.08  # Default infrastructure CAPEX share
            },
            "duration_quarters": duration_quarters
        },
        "economics": {
            "sale_price_residential": sale_price_residential,
            "sale_price_commercial": sale_price_commercial,
            "construction_cost": construction_cost,
            "infra_cost_per_m2": infra_cost_per_m2,
            "discount_rate_annual": discount_rate_annual
        },
        "schedule": {
            "construction_distribution": [0.05, 0.05, 0.90],
            "sales_distribution": [0.0] * 12 + [1.0 / 6] * 6  # Last 6 quarters
        }
    }
    
    return engine_input


def format_engine_output_to_api_response(engine_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format engine output into API response structure.
    
    Args:
        engine_result: Result from engine.run_full_model()
    
    Returns:
        API response dictionary
    """
    # Extract KPIs
    kpi = engine_result.get("kpi", {})
    series = engine_result.get("series", {})
    sums = engine_result.get("sums", {})
    areas = engine_result.get("areas", {})
    
    # Build cashflow table
    capex_series = series.get("capex", [])
    revenue_series = series.get("revenue", [])
    cashflow_series = series.get("cashflow", [])
    
    cashflow_table = []
    for i in range(len(cashflow_series)):
        cashflow_table.append({
            "period": i,
            "revenue": revenue_series[i] if i < len(revenue_series) else 0,
            "capex": capex_series[i] if i < len(capex_series) else 0,
            "opex": 0,  # Not implemented yet
            "tax": 0,  # Not implemented yet
            "fcf": cashflow_series[i] if i < len(cashflow_series) else 0
        })
    
    # Build response
    response = {
        "kpi": {
            "npv": kpi.get("npv", 0),
            "irrAnnual": kpi.get("irr", 0),
            "paybackQuarters": kpi.get("payback_quarter", -1),
            "roiPct": kpi.get("roi", 0) * 100  # Convert to percentage
        },
        "cashflow": cashflow_table,
        "areas": {
            "gfa": areas.get("gross_floor_area", 0),
            "residential": areas.get("residential_area", 0),
            "commercial": areas.get("commercial_area", 0),
            "infrastructure": areas.get("infrastructure_area", 0)
        },
        "sums": {
            "capex": sums.get("capex", 0),
            "revenue": sums.get("revenue", 0),
            "net_profit": sums.get("net_profit", 0)
        },
        "full_model_json": engine_result,  # Include full engine output
        "warnings": []
    }
    
    return response


def run_financial_calculation(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main facade function for financial calculations.
    Transforms payload, runs engine, returns formatted response.
    
    Args:
        payload: API request payload from frontend
    
    Returns:
        API response dictionary
    """
    print("[FACADE] Running financial calculation...")
    
    try:
        # Transform payload to engine input
        engine_input = transform_payload_to_engine_input(payload)
        
        print(f"[FACADE] Project: {engine_input['project']['name']}")
        print(f"[FACADE] Site: {engine_input['project']['site_area_ha']} ha")
        print(f"[FACADE] Duration: {engine_input['project']['duration_quarters']} quarters")
        
        # Run engine
        engine_result = run_full_model(input_data=engine_input)
        
        # Format response
        response = format_engine_output_to_api_response(engine_result)
        
        print(f"[FACADE] NPV: {response['kpi']['npv']:,.0f} RUB")
        print(f"[FACADE] IRR: {response['kpi']['irrAnnual']:.2%}")
        print("[FACADE] Calculation complete")
        
        return response
        
    except Exception as e:
        print(f"[FACADE ERROR] {e}")
        import traceback
        traceback.print_exc()
        
        # Return error response
        return {
            "kpi": {
                "npv": 0,
                "irrAnnual": 0,
                "paybackQuarters": -1,
                "roiPct": 0
            },
            "cashflow": [],
            "areas": {},
            "sums": {},
            "full_model_json": None,
            "warnings": [f"Calculation error: {str(e)}"]
        }


def optimize_project(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Facade for project optimization (placeholder for real optimizer).
    
    Args:
        payload: API request payload
    
    Returns:
        Optimization result
    """
    print("[FACADE] Optimization requested (not implemented)")
    
    # For now, return "no optimization" result
    return {
        "optimization_status": "not_implemented",
        "constraints_satisfied": False,
        "issues": ["Optimization algorithm not implemented yet"],
        "kpiBefore": {"npv": 0, "irrAnnual": 0, "paybackQuarters": 0, "roiPct": 0},
        "kpiAfter": {"npv": 0, "irrAnnual": 0, "paybackQuarters": 0, "roiPct": 0},
        "structureBefore": [],
        "structureAfter": [],
        "trajectory": [],
        "warnings": ["Optimization not available"]
    }


if __name__ == "__main__":
    # Test facade
    test_payload = {
        "site": {
            "name": "Test Project",
            "areaGa": 9.5,
            "densityM2PerHa": 18000
        },
        "structure": {
            "residentialShare": 0.75,
            "commercialShare": 0.15,
            "socialShare": 0.10
        },
        "prices": {
            "resiPrice": 150000,
            "commPriceShell": 180000
        },
        "costs": {
            "smpHousingRubM2": 75000,
            "infraCostPerM2": 15000
        },
        "timeline": {
            "horizon_quarters": 18,
            "discount_rate_annual": 0.20
        }
    }
    
    result = run_financial_calculation(test_payload)
    
    print("\n[TEST] Result:")
    print(f"  NPV: {result['kpi']['npv']:,.0f} RUB")
    print(f"  IRR: {result['kpi']['irrAnnual']:.2%}")
    print(f"  Payback: Q{result['kpi']['paybackQuarters']}")
    print(f"  ROI: {result['kpi']['roiPct']:.2f}%")
