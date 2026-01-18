"""Parser for 'inputs' sheet from Финмодель JOIS.xlsx"""

import json
import os
from typing import Any, Dict

import openpyxl

from backend.core.logger import get_logger

log = get_logger("parse_inputs")


def get_excel_file_path() -> str:
    """Get path to Финмодель JOIS.xlsx"""
    return os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "Финмодель JOIS.xlsx",
    )


def parse_inputs() -> Dict[str, Any]:
    """
    Parse 'inputs' sheet from financial model.

    Returns:
        Dict with input parameters
    """
    file_path = get_excel_file_path()

    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb["inputs"]

        log.info("Parsing 'inputs' sheet from %s", file_path)

        # Extract parameters from sheet
        # Structure: Column A = parameter name, Column B = value
        inputs_data = {}

        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True):
            if row[0] and row[1] is not None:
                key = str(row[0]).strip().lower().replace(" ", "_")
                value = row[1]
                inputs_data[key] = value

        log.info("Extracted %d input parameters", len(inputs_data))

        # Structure output
        result = {
            "site_area_ga": inputs_data.get("site_area_ga", 2.28),
            "density": inputs_data.get("density", 2.5),
            "prices": {
                "residential": inputs_data.get("price_residential_per_sqm", 130000),
                "commercial": inputs_data.get("price_commercial_per_sqm", 180000),
            },
            "financing": {
                "loan_share": inputs_data.get("loan_share", 0.70),
                "interest_rate": inputs_data.get("interest_rate", 0.12),
            },
            "discount_rate": inputs_data.get("discount_rate", 0.20),
            "tax_rates": {
                "vat": inputs_data.get("vat_rate", 0.20),
                "profit_tax": inputs_data.get("profit_tax_rate", 0.20),
                "property_tax": inputs_data.get("property_tax_rate", 0.02),
            },
            "raw_data": inputs_data,
        }

        log.info("Inputs parsed successfully")
        return result

    except FileNotFoundError:
        log.error("Excel file not found: %s", file_path)
        raise
    except Exception as exc:
        log.error("Error parsing inputs: %s", exc)
        raise
    finally:
        wb.close()


def save_inputs_json(output_path: str = None) -> str:
    """
    Parse inputs and save to JSON.

    Args:
        output_path: Path to save JSON (optional)

    Returns:
        Path to saved JSON file
    """
    if output_path is None:
        output_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "data",
            "inputs_parsed.json",
        )

    data = parse_inputs()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    log.info("Inputs saved to %s", output_path)
    return output_path

