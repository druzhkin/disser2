"""Поиск CAPEX и Revenue в Excel файле"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

try:
    df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

    print(f"File has {df.shape[0]} rows, {df.shape[1]} columns")
    print()

    # Ищем ключевые строки
    keywords = ["CAPEX", "capex", "расходы", "Расходы", "Доходы", "доходы", "Revenue", "NPV", "IRR"]

    found_rows = []
    for idx, row in df.iterrows():
        first_cell = str(row[0]).lower() if pd.notna(row[0]) else ""
        for kw in keywords:
            if kw.lower() in first_cell:
                found_rows.append((idx, str(row[0])[:50], row[1:8].tolist()))
                break

    print("Found rows with keywords:")
    for idx, label, values in found_rows:
        clean_values = [f"{v:.0f}" if isinstance(v, (int, float)) and not pd.isna(v) else str(v)[:15] for v in values]
        print(f"Row {idx}: {label:50} | {clean_values}")

    print()
    print("Row 9 (quarters):")
    print(df.iloc[9, :].tolist())

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

