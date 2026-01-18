# -*- coding: utf-8 -*-
"""
Excel parser for financial model.
Reads from EXACT ranges specified in fm_mapping.json.
Validates against control sums (tolerance ±1%).
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
import numpy as np


# Paths
MAPPING_PATH = Path(__file__).parent / "fm_mapping.json"
OUTPUT_PATH = Path(__file__).parent.parent / "reports" / "financial_model.json"


def parse_excel_range(df: pd.DataFrame, range_str: str) -> List[float]:
    """
    Parse Excel range (e.g., 'L180:AL180') and return list of floats.
    
    Args:
        df: DataFrame with Excel data (header=None)
        range_str: Excel range like "L180:AL180"
    
    Returns:
        List of float values (18 elements)
    """
    # Parse range (e.g., "L180:AL180")
    match = re.match(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', range_str)
    if not match:
        raise ValueError(f"Invalid range format: {range_str}")
    
    start_col_letter, start_row, end_col_letter, end_row = match.groups()
    start_row = int(start_row)
    end_row = int(end_row)
    
    # Convert column letters to indices
    def col_to_index(col_letter: str) -> int:
        result = 0
        for char in col_letter:
            result = result * 26 + (ord(char) - ord('A') + 1)
        return result - 1
    
    start_col_idx = col_to_index(start_col_letter)
    end_col_idx = col_to_index(end_col_letter)
    
    # Extract values
    if start_row == end_row:
        # Single row
        row_data = df.iloc[start_row - 1, start_col_idx:end_col_idx + 1]
    else:
        # Multiple rows (not expected in our case, but handle it)
        row_data = df.iloc[start_row - 1:end_row, start_col_idx:end_col_idx + 1].values.flatten()
    
    # Convert to float, replace NaN/None with 0
    values = []
    for val in row_data:
        if pd.isna(val):
            values.append(0.0)
        else:
            try:
                values.append(float(val))
            except (ValueError, TypeError):
                values.append(0.0)
    
    return values


def parse_excel_cell(df: pd.DataFrame, cell_str: str) -> float:
    """
    Parse single Excel cell (e.g., 'L389') and return float value.
    
    Args:
        df: DataFrame with Excel data
        cell_str: Excel cell like "L389"
    
    Returns:
        Float value
    """
    match = re.match(r'([A-Z]+)(\d+)', cell_str)
    if not match:
        raise ValueError(f"Invalid cell format: {cell_str}")
    
    col_letter, row = match.groups()
    row = int(row)
    
    # Convert column letter to index
    col_idx = 0
    for char in col_letter:
        col_idx = col_idx * 26 + (ord(char) - ord('A') + 1)
    col_idx -= 1
    
    # Get value
    val = df.iloc[row - 1, col_idx]
    
    if pd.isna(val):
        return 0.0
    
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0


def parse_finmodel(xlsx_path: Optional[str] = None) -> Dict:
    """
    Parse financial model from Excel using exact ranges from fm_mapping.json.
    
    Args:
        xlsx_path: Path to Excel file. If None, uses path from mapping.
    
    Returns:
        Dictionary with parsed data
    """
    # Load mapping
    with open(MAPPING_PATH, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    
    # Get Excel path
    if xlsx_path is None:
        xlsx_path = mapping["meta"]["source_file"]
    
    if not Path(xlsx_path).exists():
        raise FileNotFoundError(f"Excel file not found: {xlsx_path}")
    
    # Load Excel
    sheet = mapping["meta"]["sheet"]
    df = pd.read_excel(xlsx_path, sheet_name=sheet, header=None)
    
    # Parse all blocks
    data = {}
    
    for key, block in mapping["blocks"].items():
        if "range" in block:
            # Parse range (array of values)
            data[key] = parse_excel_range(df, block["range"])
        elif "cell" in block:
            # Parse single cell
            data[key] = parse_excel_cell(df, block["cell"])
    
    return data


def validate(data: Dict, mapping: Dict) -> None:
    """
    Validate parsed data against expected sums/values.
    Tolerance: ±1%
    
    Args:
        data: Parsed data dictionary
        mapping: Mapping configuration
    
    Raises:
        ValueError: If any value exceeds tolerance
    """
    errors = []
    
    for key, block in mapping["blocks"].items():
        # Get expected value
        expected = block.get("expected_sum") or block.get("expected_value")
        
        if expected is None:
            continue
        
        # Get actual value
        if isinstance(data[key], list):
            actual = sum(data[key])
        else:
            actual = data[key]
        
        # Calculate difference
        if expected != 0:
            diff_pct = abs((actual - expected) / expected) * 100
        else:
            diff_pct = 0 if actual == 0 else 100
        
        # Check tolerance
        if diff_pct > 1.0:
            errors.append(
                f"❌ MISMATCH: {key.upper()} expected {expected:,.0f}, "
                f"got {actual:,.0f} (Δ = {diff_pct:.2f}%)"
            )
        else:
            print(f"✅ {key.upper()}: {actual:,.0f} (Δ = {diff_pct:.3f}%)")
    
    if errors:
        raise ValueError("\n".join(errors))
    
    print("\n✅ Все показатели совпадают с Excel (±1%)")


def export_financial_model(data: Dict, output_path: Optional[Path] = None) -> None:
    """
    Export parsed data to JSON file.
    
    Args:
        data: Parsed data dictionary
        output_path: Output file path. If None, uses OUTPUT_PATH.
    """
    if output_path is None:
        output_path = OUTPUT_PATH
    
    # Ensure directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Calculate sums
    sums = {}
    series = {}
    
    for key, value in data.items():
        if isinstance(value, list):
            series[key] = value
            sums[key] = sum(value)
        else:
            # Single value (like NPV)
            series[key] = value
    
    # Build output structure
    output = {
        "meta": {
            "source": "Финмодель JOIS.xlsx",
            "sheet": "ФМ",
            "periods": 18,
            "generated_at": pd.Timestamp.now().isoformat()
        },
        "series": series,
        "sums": sums
    }
    
    # Save to file
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 Exported to: {output_path}")


def main():
    """Main execution function"""
    print("="*80)
    print("PARSING EXCEL FINANCIAL MODEL")
    print("="*80)
    print(f"Mapping: {MAPPING_PATH}")
    
    try:
        # Load mapping
        with open(MAPPING_PATH, "r", encoding="utf-8") as f:
            mapping = json.load(f)
        
        print(f"Excel: {mapping['meta']['source_file']}")
        print(f"Sheet: {mapping['meta']['sheet']}")
        print()
        
        # Parse Excel
        data = parse_finmodel()
        
        # Validate
        print("VALIDATION:")
        validate(data, mapping)
        
        # Export
        export_financial_model(data)
        
        print("\n" + "="*80)
        print("[SUCCESS] Financial model parsed and validated")
        print("="*80)
        
        return data
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
