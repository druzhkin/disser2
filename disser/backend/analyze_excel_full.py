"""Полный анализ Excel файла: данные, формулы, временные ряды"""
import pandas as pd
import openpyxl
from openpyxl import load_workbook
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 80)
print("ПОЛНЫЙ АНАЛИЗ 'Финмодель JOIS.xlsx'")
print("=" * 80)

# 1. Загрузка с openpyxl для чтения формул
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

# 2. Загрузка с pandas для чтения значений
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print(f"\nРазмер листа: {df.shape[0]} строк x {df.shape[1]} столбцов")
print()

# 3. Извлечение временной шкалы
print("-" * 80)
print("1. ВРЕМЕННАЯ ШКАЛА (QUARTERS)")
print("-" * 80)
quarters_row = df.iloc[9, 1:11].tolist()
quarters = [str(q) if pd.notna(q) else "" for q in quarters_row]
print(f"Quarters: {quarters}")
print(f"Количество периодов: {len([q for q in quarters if q])}")
print()

# 4. Извлечение ключевых строк с формулами
print("-" * 80)
print("2. КЛЮЧЕВЫЕ ПОКАЗАТЕЛИ И ИХ ФОРМУЛЫ")
print("-" * 80)

key_rows = {
    180: "Расходы (CAPEX)",
    228: "Доходы (Revenue)",
    255: "Валовая прибыль (без финансирования)",
    285: "Чистая прибыль (без финансирования)",
    286: "Доходность IRR (без финансирования)",
    288: "Cash out (без финансирования)",
    289: "NPV (без финансирования)",
    368: "Валовая прибыль (с финансированием)",
    369: "Чистая прибыль (с финансированием)",
    380: "Доходность IRR (с финансированием)",
    381: "Потребность в собственных средствах",
    383: "NPV (с финансированием)",
}

data_extracted = {}

for row_num, label in key_rows.items():
    # Значения из pandas
    values = df.iloc[row_num, 1:11].tolist()
    values_clean = [float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0 for v in values]
    
    # Формулы из openpyxl (первая ячейка с данными)
    cell = ws.cell(row=row_num + 1, column=2)  # +1 т.к. openpyxl индексация с 1
    formula = cell.value if isinstance(cell.value, str) and cell.value.startswith('=') else None
    
    total = sum(values_clean)
    
    data_extracted[label] = {
        "row": row_num,
        "values": values_clean,
        "total": total,
        "formula": formula
    }
    
    print(f"\nСтрока {row_num}: {label}")
    print(f"  Всего: {total:,.0f} руб = {total/1e6:,.1f} млн")
    if formula:
        print(f"  Формула: {formula[:80]}")
    print(f"  Q1-Q3: {values_clean[:3]}")

# 5. Анализ временных рядов
print()
print("-" * 80)
print("3. АНАЛИЗ ВРЕМЕННЫХ РЯДОВ (CASHFLOW)")
print("-" * 80)

capex_values = data_extracted["Расходы (CAPEX)"]["values"]
revenue_values = data_extracted["Доходы (Revenue)"]["values"]

print("\nCAPEX по кварталам (млн):")
for i, (q, v) in enumerate(zip(quarters, capex_values)):
    if q:
        print(f"  {q}: {v/1e6:>10.1f} млн")

print("\nRevenue по кварталам (млн):")
for i, (q, v) in enumerate(zip(quarters, revenue_values)):
    if q:
        print(f"  {q}: {v/1e6:>10.1f} млн")

print("\nNet Cash Flow по кварталам (млн):")
for i, (q, c, r) in enumerate(zip(quarters, capex_values, revenue_values)):
    if q:
        net_cf = r - abs(c)
        print(f"  {q}: {net_cf/1e6:>10.1f} млн")

# 6. Проверка NPV расчета
print()
print("-" * 80)
print("4. ПРОВЕРКА NPV РАСЧЕТА")
print("-" * 80)

npv_no_fin = data_extracted["NPV (без финансирования)"]["total"]
npv_with_fin = data_extracted["NPV (с финансированием)"]["total"]

print(f"NPV (без финансирования): {npv_no_fin:,.0f} руб = {npv_no_fin/1e6:,.1f} млн")
print(f"NPV (с финансированием):  {npv_with_fin:,.0f} руб = {npv_with_fin/1e6:,.1f} млн")

# Формула NPV
npv_formula = data_extracted["NPV (без финансирования)"]["formula"]
if npv_formula:
    print(f"Формула NPV: {npv_formula}")

# 7. Проверка IRR расчета
print()
print("-" * 80)
print("5. ПРОВЕРКА IRR РАСЧЕТА")
print("-" * 80)

irr_no_fin_row = df.iloc[286, 1:11].tolist()
irr_with_fin_row = df.iloc[380, 1:11].tolist()

irr_no_fin = irr_no_fin_row[0] if pd.notna(irr_no_fin_row[0]) else 0
irr_with_fin = irr_with_fin_row[0] if pd.notna(irr_with_fin_row[0]) else 0

print(f"IRR (без финансирования): {irr_no_fin:.2%}" if isinstance(irr_no_fin, (int, float)) else f"IRR: {irr_no_fin}")
print(f"IRR (с финансированием):  {irr_with_fin:.2%}" if isinstance(irr_with_fin, (int, float)) else f"IRR: {irr_with_fin}")

# 8. Сохранение в JSON
print()
print("-" * 80)
print("6. СОХРАНЕНИЕ ЭТАЛОННЫХ ДАННЫХ")
print("-" * 80)

etalon_data = {
    "source": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "quarters": quarters,
    "without_financing": {
        "capex": {
            "values": capex_values,
            "total": sum(capex_values),
            "unit": "rub"
        },
        "revenue": {
            "values": revenue_values,
            "total": sum(revenue_values),
            "unit": "rub"
        },
        "gross_profit": data_extracted["Валовая прибыль (без финансирования)"]["total"],
        "net_profit": data_extracted["Чистая прибыль (без финансирования)"]["total"],
        "cash_out": data_extracted["Cash out (без финансирования)"]["total"],
        "npv": npv_no_fin,
        "irr": irr_no_fin
    },
    "with_financing": {
        "gross_profit": data_extracted["Валовая прибыль (с финансированием)"]["total"],
        "net_profit": data_extracted["Чистая прибыль (с финансированием)"]["total"],
        "cash_required": data_extracted["Потребность в собственных средствах"]["total"],
        "npv": npv_with_fin,
        "irr": irr_with_fin
    }
}

output_path = os.path.join(os.path.dirname(__file__), "data", "etalon_data.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(etalon_data, f, indent=2, ensure_ascii=False)

print(f"Данные сохранены в: {output_path}")

print()
print("=" * 80)
print("АНАЛИЗ ЗАВЕРШЕН")
print("=" * 80)

