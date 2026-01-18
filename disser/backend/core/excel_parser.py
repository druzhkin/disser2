"""
Excel parser for financial model extraction
Extracts CAPEX, Revenue, and Financing data from Финмодель JOIS.xlsx
"""

import pandas as pd
from typing import Dict, List, Any
import os


def parse_financial_model_excel(file_path: str = "C:/dev/disser/Финмодель JOIS.xlsx", sheet_name: str = "ФМ") -> Dict[str, Any]:
    """
    Parse financial model from Excel file
    
    Args:
        file_path: Path to Excel file
        sheet_name: Sheet name (default "ФМ")
    
    Returns:
        Dictionary with cashflow data by quarter
    """
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    
    # Read Excel file
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    
    # Extract quarters (assumed in row 0 or 1)
    # Format: 2027Q4, 2028Q1, ..., 2032Q1
    quarters_row = 0
    timeline = []
    
    # Find quarters row
    for idx in range(5):
        row_data = df.iloc[idx].astype(str)
        if any('Q' in str(val) and ('2027' in str(val) or '2028' in str(val)) for val in row_data):
            quarters_row = idx
            timeline = [str(val).strip() for val in row_data[1:19] if 'Q' in str(val)]
            break
    
    if not timeline:
        # Fallback: generate quarters Q0-Q18
        timeline = [f"Q{i}" for i in range(18)]
    
    # Extract CAPEX (rows 4'0-4'8)
    # Row 4'0: Расходы
    # Row 4'1: Вход в проект
    # Row 4'2: ИРД
    # Row 4'4: Проектирование
    # Row 4'5: Технические условия
    # Row 4'8: СМР (ЖК, коммерция, соцобъекты, спорт, реновация)
    
    capex_data = {}
    revenue_data = {}
    financing_data = {}
    
    # Find rows by keywords
    for idx, row in df.iterrows():
        row_str = str(row[0]).lower() if pd.notna(row[0]) else ""
        
        # CAPEX rows
        if "расходы" in row_str or "capex" in row_str:
            capex_data["total"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "вход в проект" in row_str or "земля" in row_str:
            capex_data["land"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "ирд" in row_str or "предпроект" in row_str:
            capex_data["predev"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "проектирование" in row_str:
            capex_data["design"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "технические условия" in row_str or "техусловия" in row_str:
            capex_data["utilities"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "смр" in row_str or "строительство" in row_str:
            capex_data["construction"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        
        # REVENUE rows
        elif "доходы" in row_str and "прочие" not in row_str:
            revenue_data["total"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "доход от продаж" in row_str or ("продажа" in row_str and "помещен" in row_str):
            revenue_data["sales"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        
        # FINANCING rows
        elif "налог" in row_str:
            financing_data["taxes"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
        elif "мезонин" in row_str or "кредит" in row_str:
            financing_data["credit"] = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, 19)]
    
    # If specific CAPEX rows not found, try to extract from total row
    if not capex_data and len(df) > 40:
        # Try to find CAPEX row by scanning first 50 rows
        for idx in range(50):
            row = df.iloc[idx]
            row_values = [float(row[i]) if pd.notna(row[i]) and str(row[i]).replace('.','').replace('-','').isdigit() else 0.0 for i in range(1, min(19, len(row)))]
            # If row has negative values and starts with negative number, might be CAPEX
            if len(row_values) >= 18 and any(v < 0 for v in row_values[:5]):
                capex_data["total"] = row_values
                break
    
    # Build cashflow array
    cashflow = []
    
    for q in range(18):
        # CAPEX (negative values)
        capex_q = capex_data.get("total", [0]*18)[q] if "total" in capex_data else sum([
            capex_data.get("land", [0]*18)[q],
            capex_data.get("predev", [0]*18)[q],
            capex_data.get("design", [0]*18)[q],
            capex_data.get("utilities", [0]*18)[q],
            capex_data.get("construction", [0]*18)[q]
        ])
        
        # Revenue (positive values)
        revenue_q = revenue_data.get("sales", revenue_data.get("total", [0]*18))[q] if revenue_data else 0.0
        
        # Financing (can be positive or negative)
        financing_q = sum([
            financing_data.get("taxes", [0]*18)[q],
            financing_data.get("credit", [0]*18)[q]
        ]) if financing_data else 0.0
        
        # Net cash flow
        net_cf = revenue_q - abs(capex_q) + financing_q
        
        cashflow.append({
            "quarter": q,
            "label": timeline[q] if q < len(timeline) else f"Q{q}",
            "capex": -abs(capex_q),  # Always negative
            "revenue": revenue_q,
            "financing": financing_q,
            "net_cf": net_cf
        })
    
    return {
        "source_file": file_path,
        "sheet": sheet_name,
        "timeline": timeline,
        "cashflow": cashflow,
        "capex_data": capex_data,
        "revenue_data": revenue_data,
        "financing_data": financing_data
    }


def build_cashflow_from_excel(path: str = "C:/dev/disser/Финмодель JOIS.xlsx", sheet_name: str = "ФМ") -> List[Dict[str, Any]]:
    """
    Build cashflow array from Excel file
    
    Returns:
        List of cashflow dictionaries by quarter
    """
    result = parse_financial_model_excel(path, sheet_name)
    return result["cashflow"]


if __name__ == "__main__":
    # Test parser
    try:
        data = parse_financial_model_excel()
        print("Successfully parsed Excel file")
        print(f"Timeline: {data['timeline']}")
        print(f"Cashflow periods: {len(data['cashflow'])}")
        print(f"\nFirst 3 periods:")
        for cf in data['cashflow'][:3]:
            print(f"  {cf['label']}: CAPEX={cf['capex']/1e6:.1f}M, Revenue={cf['revenue']/1e6:.1f}M, Net={cf['net_cf']/1e6:.1f}M")
    except Exception as e:
        print(f"Error: {e}")

