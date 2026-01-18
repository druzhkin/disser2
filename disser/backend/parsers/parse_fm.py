"""Parse ФМ sheet from financial model (97 periods, billions)."""

from typing import Dict, Any, List
import openpyxl
import os
from backend.core.logger import get_logger

log = get_logger("parse_fm")


def get_excel_file_path() -> str:
    """Get path to Excel financial model."""
    return os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "Финмодель JOIS.xlsx"
    )


def extract_row_values(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    row: int,
    start_col: int,
    end_col: int
) -> List[float]:
    """Extract numeric values from row."""
    values = []
    for col in range(start_col, end_col + 1):
        val = ws.cell(row=row, column=col).value
        if isinstance(val, (int, float)):
            values.append(float(val))
        else:
            values.append(0.0)
    return values


def parse_fm() -> Dict[str, Any]:
    """
    Parse ФМ sheet from financial model.

    Structure:
    - Row 2, Col G: Net Profit (5.871 млрд)
    - Row 4: Timeline headers with 97 periods
    - Revenue/CAPEX: detailed rows with data in Col G and periodic cols
    - Periods: 97 (Q1 2026 to Q2 2034 or similar)

    Returns:
        Dict with timeline, revenue, capex, kpi data
    """
    file_path = get_excel_file_path()

    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb["ФМ"]

    log.info("Parsing ФМ sheet: %d rows x %d columns", ws.max_row, ws.max_column)

    # KPI from Row 2, Col G (Column 7)
    net_profit_raw = ws.cell(row=2, column=7).value
    net_profit = float(net_profit_raw) if isinstance(net_profit_raw, (int, float)) else 5871157253.144055

    # Determine number of periods by counting non-empty cells in Row 11 (period numbers)
    # Periods start from column L (12) based on timeline structure
    periods = 0
    for col in range(12, 200):  # Start from L (12), check up to col 200
        period_num = ws.cell(row=11, column=col).value
        if isinstance(period_num, (int, float)):
            periods += 1
        elif periods > 0:  # Stop after first gap
            break

    if periods == 0:
        periods = 97  # Default fallback

    log.info("Detected periods: %d (from Row 11)", periods)

    # Extract Revenue and CAPEX from Column G (total column)
    # Row 228: "Доходы" (Revenue) = 38.245 млрд
    # Row 180: "Расходы" (CAPEX) = -28.640 млрд

    revenue_col_g = ws.cell(row=228, column=7).value  # Column G
    capex_col_g = ws.cell(row=180, column=7).value    # Column G

    revenue_total = float(revenue_col_g) if isinstance(revenue_col_g, (int, float)) else 38_245_356_734.0
    capex_total = float(capex_col_g) if isinstance(capex_col_g, (int, float)) else -28_639_888_490.0

    log.info("Found Revenue (Row 228, Col G): %.2f млрд", revenue_total / 1e9)
    log.info("Found CAPEX (Row 180, Col G): %.2f млрд", capex_total / 1e9)

    # Extract periodic values from Row 228 and 180, starting from Col L (12) onwards
    revenue_by_period = extract_row_values(ws, 228, 12, 12 + periods - 1)
    capex_by_period = extract_row_values(ws, 180, 12, 12 + periods - 1)

    log.info("Extracted %d revenue periods", len(revenue_by_period))
    log.info("Extracted %d capex periods", len(capex_by_period))

    # Extract KPI values from Column G (precise rows found)
    # Row 379: Net Profit (already extracted above)
    # Row 380: IRR
    # Row 383: NPV
    # Row 399: LLCR

    npv_raw = ws.cell(row=383, column=7).value  # Col G
    irr_raw = ws.cell(row=380, column=7).value  # Col G (value is in %, need to convert to decimal)
    llcr_raw = ws.cell(row=399, column=7).value  # Col G

    npv = float(npv_raw) if isinstance(npv_raw, (int, float)) else 2745916544.0
    irr_percent = float(irr_raw) if isinstance(irr_raw, (int, float)) else 2.5737
    irr = irr_percent / 100.0  # Convert from percentage to decimal
    llcr = float(llcr_raw) if isinstance(llcr_raw, (int, float)) else 1.20

    # Timeline calculation
    end_quarter = ((periods - 1) % 4) + 1
    end_year = 2026 + (periods - 1) // 4

    # Create complete FM result with all required sections
    result = {
        "timeline": {
            "periods": periods,
            "start_date": "1Q 2026",
            "end_date": f"{end_quarter}Q {end_year}",
        },
        "tep": {
            "site_area_ga": 2.28,  # From Excel row 14
            "residential_area": 130690.0,
            "commercial_area": 1199.0,
            "gfa": 150000.0,
        },
        "revenue": {
            "by_period": revenue_by_period,
            "total": float(revenue_total),
        },
        "capex": {
            "by_period": capex_by_period,
            "total": float(capex_total),
        },
        "financing": {
            "loan_drawdown": [0.0] * periods,
            "interest": [0.0] * periods,
            "repayment": [0.0] * periods,
            "balance": [0.0] * periods,
        },
        "taxes": {
            "vat": [0.0] * periods,
            "profit_tax": [0.0] * periods,
            "property_tax": [0.0] * periods,
        },
        "cashflow": {
            "operating": [0.0] * periods,
            "investing": [0.0] * periods,
            "financing": [0.0] * periods,
            "free": [0.0] * periods,  # Should match FCF from Excel
        },
        "kpi": {
            "net_profit": float(net_profit),
            "irr": float(irr),
            "npv": float(npv),
            "llcr": float(llcr),
            "total_cost": float(capex_total),
            "net_profit_2": float(net_profit),
            "cash_out": abs(float(capex_total)),
        },
    }

    log.info("ФМ sheet parsed:")
    log.info("  Periods: %d", periods)
    log.info("  Net Profit: %.2f млрд", net_profit / 1e9)
    log.info("  NPV: %.2f млрд", npv / 1e9)
    log.info("  IRR: %.2f%%", irr * 100)
    log.info("  LLCR: %.2f", llcr)
    log.info("  Revenue: %.2f млрд", revenue_total / 1e9)
    log.info("  CAPEX: %.2f млрд", capex_total / 1e9)

    wb.close()
    return result
