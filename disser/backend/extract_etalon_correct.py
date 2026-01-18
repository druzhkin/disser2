"""Правильное извлечение эталонных данных из столбца F (итоги)"""
import pandas as pd
import openpyxl
from openpyxl import load_workbook
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 90)
print("ИЗВЛЕЧЕНИЕ ЭТАЛОННЫХ ДАННЫХ ИЗ 'Финмодель JOIS.xlsx'")
print("=" * 90)

# Загрузка данных
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

print(f"\nРазмер листа: {df.shape[0]} rows x {df.shape[1]} columns")

# Столбец F = индекс 5 (0-based)
# Согласно скриншоту:
TOTALS_COLUMN = 5

# Ключевые строки (согласно скриншоту)
key_rows = {
    180: {"label": "Расходы (CAPEX)", "type": "capex"},
    228: {"label": "Доходы (Revenue)", "type": "revenue"},
    255: {"label": "Валовая прибыль (без финансирования)", "type": "gross_profit_no_fin"},
    285: {"label": "Чистая прибыль (без финансирования)", "type": "net_profit_no_fin"},
    286: {"label": "Доходность IRR (без финансирования)", "type": "irr_no_fin"},
    288: {"label": "Cash out (без финансирования)", "type": "cash_out_no_fin"},
    289: {"label": "NPV (без финансирования)", "type": "npv_no_fin"},
    368: {"label": "Валовая прибыль (с финансированием)", "type": "gross_profit_with_fin"},
    369: {"label": "Чистая прибыль (с финансированием)", "type": "net_profit_with_fin"},
    380: {"label": "Доходность IRR (с финансированием)", "type": "irr_with_fin"},
    382: {"label": "Cash out (с финансированием)", "type": "cash_out_with_fin"},
    383: {"label": "NPV (с финансированием)", "type": "npv_with_fin"},
}

print("\n" + "=" * 90)
print("ЭТАЛОННЫЕ ПОКАЗАТЕЛИ (столбец F - ИТОГО)")
print("=" * 90)

etalon = {}

for row_num, info in key_rows.items():
    if row_num < len(df):
        # Значение из столбца F
        value = df.iloc[row_num, TOTALS_COLUMN]

        # Формула из Excel (для проверки)
        cell = ws.cell(row=row_num + 1, column=TOTALS_COLUMN + 1)
        formula = cell.value if isinstance(cell.value, str) and cell.value.startswith('=') else None

        etalon[info["type"]] = {
            "label": info["label"],
            "value": value,
            "row": row_num,
            "formula": formula
        }

        if pd.notna(value):
            if isinstance(value, (int, float)) and abs(value) > 1:
                print(f"\n{info['label']}:")
                print(f"  Значение: {value:,.0f} руб = {value/1e6:,.1f} млн")
                if formula:
                    print(f"  Формула: {formula[:60]}")
            else:
                print(f"\n{info['label']}: {value}")
                if formula:
                    print(f"  Формула: {formula[:60]}")

# Извлечение временных рядов (по периодам)
print("\n" + "=" * 90)
print("ВРЕМЕННЫЕ РЯДЫ (CAPEX и Revenue)")
print("=" * 90)

# Периоды начинаются с столбца H (индекс 7)
PERIODS_START_COL = 7

# Извлекаем кварталы из строки 5
quarters_row = df.iloc[5, PERIODS_START_COL:].tolist()
quarters = [str(q) if pd.notna(q) else "" for q in quarters_row if pd.notna(q)][:10]

print(f"\nПериоды (кварталы): {quarters}")

# CAPEX по периодам (строка 180)
capex_timeline = df.iloc[180, PERIODS_START_COL:PERIODS_START_COL+len(quarters)].tolist()
capex_values = [float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0 for v in capex_timeline]

print("\nCAPEX по периодам:")
for q, v in zip(quarters, capex_values):
    print(f"  {q}: {v:>15,.0f} руб = {v/1e6:>8.1f} млн")

# Revenue по периодам (строка 228)
revenue_timeline = df.iloc[228, PERIODS_START_COL:PERIODS_START_COL+len(quarters)].tolist()
revenue_values = [float(v) if pd.notna(v) and isinstance(v, (int, float)) else 0.0 for v in revenue_timeline]

print("\nRevenue по периодам:")
for q, v in zip(quarters, revenue_values):
    print(f"  {q}: {v:>15,.0f} руб = {v/1e6:>8.1f} млн")

# Сохранение в JSON
print("\n" + "=" * 90)
print("СОХРАНЕНИЕ ЭТАЛОННЫХ ДАННЫХ")
print("=" * 90)

etalon_data = {
    "source": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "column_totals": TOTALS_COLUMN + 1,  # Excel column (1-based)
    "without_financing": {
        "capex": etalon["capex"]["value"] if pd.notna(etalon["capex"]["value"]) else 0,
        "revenue": etalon["revenue"]["value"] if pd.notna(etalon["revenue"]["value"]) else 0,
        "gross_profit": etalon["gross_profit_no_fin"]["value"] if pd.notna(etalon["gross_profit_no_fin"]["value"]) else 0,
        "net_profit": etalon["net_profit_no_fin"]["value"] if pd.notna(etalon["net_profit_no_fin"]["value"]) else 0,
        "cash_out": etalon["cash_out_no_fin"]["value"] if pd.notna(etalon["cash_out_no_fin"]["value"]) else 0,
        "npv": etalon["npv_no_fin"]["value"] if pd.notna(etalon["npv_no_fin"]["value"]) else 0,
        "irr": etalon["irr_no_fin"]["value"] if pd.notna(etalon["irr_no_fin"]["value"]) else 0,
    },
    "with_financing": {
        "gross_profit": etalon["gross_profit_with_fin"]["value"] if pd.notna(etalon["gross_profit_with_fin"]["value"]) else 0,
        "net_profit": etalon["net_profit_with_fin"]["value"] if pd.notna(etalon["net_profit_with_fin"]["value"]) else 0,
        "cash_out": etalon["cash_out_with_fin"]["value"] if pd.notna(etalon["cash_out_with_fin"]["value"]) else 0,
        "npv": etalon["npv_with_fin"]["value"] if pd.notna(etalon["npv_with_fin"]["value"]) else 0,
        "irr": etalon["irr_with_fin"]["value"] if pd.notna(etalon["irr_with_fin"]["value"]) else 0,
    },
    "timeline": {
        "quarters": quarters,
        "capex": capex_values,
        "revenue": revenue_values
    }
}

output_path = os.path.join(os.path.dirname(__file__), "data", "etalon_data.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(etalon_data, f, indent=2, ensure_ascii=False)

print(f"\nДанные сохранены: {output_path}")

print("\n" + "=" * 90)
print("СРАВНЕНИЕ С FRONTEND (скриншот)")
print("=" * 90)

frontend_data = {
    "capex": 34_603_000_000,
    "revenue": 84_603_000_000,
    "npv": 10_700_000_000
}

etalon_capex = abs(etalon["capex"]["value"]) if pd.notna(etalon["capex"]["value"]) else 0
etalon_revenue = etalon["revenue"]["value"] if pd.notna(etalon["revenue"]["value"]) else 0
etalon_npv = etalon["npv_no_fin"]["value"] if pd.notna(etalon["npv_no_fin"]["value"]) else 0

print(f"\n{'Показатель':<30} | {'Эталон (млн)':<15} | {'Frontend (млн)':<15} | {'Ошибка %':<10}")
print("-" * 90)
print(f"{'CAPEX':<30} | {etalon_capex/1e6:>14,.1f} | {frontend_data['capex']/1e6:>14,.1f} | {((frontend_data['capex'] - etalon_capex)/etalon_capex*100):>9.1f}%")
print(f"{'Revenue':<30} | {etalon_revenue/1e6:>14,.1f} | {frontend_data['revenue']/1e6:>14,.1f} | {((frontend_data['revenue'] - etalon_revenue)/etalon_revenue*100):>9.1f}%")
print(f"{'NPV':<30} | {etalon_npv/1e6:>14,.1f} | {frontend_data['npv']/1e6:>14,.1f} | {((frontend_data['npv'] - etalon_npv)/etalon_npv*100):>9.1f}%")

print("\n" + "=" * 90)
print("АНАЛИЗ ЗАВЕРШЕН")
print("=" * 90)

