"""Поиск точных строк с данными в Excel"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print(f"File: {df.shape[0]} rows x {df.shape[1]} columns")
print()

# Ключевые слова для поиска
keywords = {
    "Расходы": ["расходы", "capex", "затраты"],
    "Доходы": ["доходы", "revenue", "выручка"],
    "Валовая прибыль": ["валовая прибыль", "gross profit"],
    "Чистая прибыль": ["чистая прибыль", "net profit"],
    "IRR": ["доходность", "irr"],
    "NPV": ["npv"],
    "Cash out": ["cash out", "потребность в средствах"]
}

found = {}

for idx, row in df.iterrows():
    cell = str(row[0]).lower() if pd.notna(row[0]) else ""
    
    for label, kws in keywords.items():
        for kw in kws:
            if kw.lower() in cell:
                # Извлекаем значения
                values = row[1:11].tolist()
                values_clean = [float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0 for v in values]
                total = sum(values_clean)
                
                if total != 0:  # Только строки с данными
                    if label not in found:
                        found[label] = []
                    found[label].append({
                        "row": idx,
                        "label": str(row[0])[:60],
                        "total": total,
                        "first_3": values_clean[:3]
                    })
                break

print("Найденные строки с данными:")
print("=" * 80)

for label, rows in found.items():
    print(f"\n{label}:")
    for r in rows:
        print(f"  Row {r['row']}: {r['label']}")
        print(f"    Total: {r['total']:,.0f} руб = {r['total']/1e6:,.1f} млн")
        print(f"    First 3 quarters: {r['first_3']}")

