"""
ПОЛНЫЙ АНАЛИЗ Excel файла "Финмодель JOIS.xlsx"
Извлекает ВСЕ данные, формулы, зависимости
"""
import pandas as pd
from openpyxl import load_workbook
import os
import json
import re

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ПОЛНЫЙ АНАЛИЗ 'Финмодель JOIS.xlsx'")
print("=" * 100)

# 1. Загрузка с openpyxl (для формул)
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

# 2. Загрузка с pandas (для значений)
df_values = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print(f"\nРазмер листа: {ws.max_row} rows x {ws.max_column} columns")
print(f"Pandas shape: {df_values.shape}")

# 3. ПОИСК БОЛЬШИХ ЧИСЕЛ (эталонные показатели)
print("\n" + "=" * 100)
print("1. ПОИСК ЭТАЛОННЫХ ПОКАЗАТЕЛЕЙ (большие числа > 1 млн)")
print("=" * 100)

target_numbers = {
    28539888430: "CAPEX (расходы)",
    38245356734: "Revenue (доходы)",
    9665468244: "Валовая прибыль",
    6514759821: "Чистая прибыль",
    34883118381: "Cash out",
    1017274438: "NPV",
    # Округленные варианты
    28539888: "CAPEX / 1000",
    38245356: "Revenue / 1000",
}

found_cells = {}

for row in range(1, ws.max_row + 1):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)

        # Проверка значения
        if isinstance(cell.value, (int, float)):
            for target, label in target_numbers.items():
                # Проверка с погрешностью ±1000
                if abs(cell.value - target) < 1000:
                    key = f"{label} ({target})"
                    if key not in found_cells:
                        found_cells[key] = []

                    # Получить формулу из этой ячейки
                    formula = None
                    if isinstance(cell.value, str) and cell.value.startswith('='):
                        formula = cell.value

                    found_cells[key].append({
                        "cell": f"{cell.column_letter}{row}",
                        "row": row,
                        "col": col,
                        "value": cell.value,
                        "formula": formula
                    })

print("\nНайденные ячейки с эталонными показателями:")
for label, cells in found_cells.items():
    print(f"\n{label}:")
    for c in cells:
        print(f"  {c['cell']}: {c['value']:,.0f}")
        if c['formula']:
            print(f"    Формула: {c['formula'][:80]}")

# 4. ПОЛНОЕ СКАНИРОВАНИЕ ЯЧЕЕК С ФОРМУЛАМИ
print("\n" + "=" * 100)
print("2. ВСЕ ЯЧЕЙКИ С ФОРМУЛАМИ (строки 170-400)")
print("=" * 100)

formulas_found = []

for row in range(170, min(400, ws.max_row + 1)):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)

        # Ищем формулы
        if cell.value and isinstance(cell.value, str) and cell.value.startswith('='):
            # Получить значение из pandas
            val_from_pandas = df_values.iloc[row-1, col-1] if row-1 < len(df_values) and col-1 < len(df_values.columns) else None

            formulas_found.append({
                "cell": f"{cell.column_letter}{row}",
                "row": row,
                "col": col,
                "formula": cell.value,
                "computed_value": val_from_pandas
            })

print(f"\nНайдено формул: {len(formulas_found)}")
print("\nПримеры формул (первые 20):")
for f in formulas_found[:20]:
    print(f"\n{f['cell']}: {f['formula'][:60]}")
    if pd.notna(f['computed_value']):
        print(f"  Результат: {f['computed_value']}")

# 5. ИЗВЛЕЧЕНИЕ ВРЕМЕННОЙ ШКАЛЫ (кварталы)
print("\n" + "=" * 100)
print("3. ВРЕМЕННАЯ ШКАЛА (QUARTERS)")
print("=" * 100)

quarters = []
quarters_row_num = None

# Ищем строку с кварталами (Q1 2024, Q2 2024...)
for row in range(1, 20):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        if cell.value and isinstance(cell.value, str) and 'Q' in cell.value and '202' in cell.value:
            quarters_row_num = row
            break
    if quarters_row_num:
        break

if quarters_row_num:
    print(f"Кварталы найдены в строке {quarters_row_num}")
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=quarters_row_num, column=col)
        if cell.value and isinstance(cell.value, str) and 'Q' in cell.value:
            quarters.append({
                "col": col,
                "letter": cell.column_letter,
                "quarter": cell.value
            })

    print(f"Найдено кварталов: {len(quarters)}")
    for q in quarters:
        print(f"  {q['letter']}: {q['quarter']}")

# 6. ПОИСК КЛЮЧЕВЫХ СТРОК ПО МЕТКАМ
print("\n" + "=" * 100)
print("4. ПОИСК КЛЮЧЕВЫХ СТРОК (CAPEX, Revenue, NPV, IRR)")
print("=" * 100)

key_rows = {}
keywords = {
    "расходы": "CAPEX",
    "доходы": "Revenue",
    "валовая прибыль": "Gross Profit",
    "чистая прибыль": "Net Profit",
    "доходность": "IRR",
    "npv": "NPV",
    "cash out": "Cash Out"
}

for row in range(1, ws.max_row + 1):
    cell_a = ws.cell(row=row, column=1)  # Колонка A (метки)
    if cell_a.value and isinstance(cell_a.value, str):
        label_lower = cell_a.value.lower().strip()

        for keyword, category in keywords.items():
            if keyword in label_lower:
                # Проверяем, есть ли данные в этой строке
                has_data = False
                row_data = []

                for col in range(1, ws.max_column + 1):
                    cell = ws.cell(row=row, column=col)
                    if isinstance(cell.value, (int, float)) and abs(cell.value) > 100000:
                        has_data = True
                    row_data.append(cell.value)

                if has_data:
                    if category not in key_rows:
                        key_rows[category] = []

                    key_rows[category].append({
                        "row": row,
                        "label": cell_a.value[:50],
                        "data": row_data[:15]
                    })

print("\nКлючевые строки по категориям:")
for category, rows in key_rows.items():
    print(f"\n{category}:")
    for r in rows:
        print(f"  Row {r['row']}: {r['label']}")
        # Показать первые ненулевые значения
        non_zero = [v for v in r['data'] if isinstance(v, (int, float)) and abs(v) > 1000]
        if non_zero:
            print(f"    Значения: {[f'{v:,.0f}' for v in non_zero[:3]]}")

# 7. СОХРАНЕНИЕ ПОЛНОГО АНАЛИЗА
print("\n" + "=" * 100)
print("5. СОХРАНЕНИЕ РЕЗУЛЬТАТОВ")
print("=" * 100)

analysis_result = {
    "file": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "dimensions": {
        "rows": ws.max_row,
        "columns": ws.max_column
    },
    "quarters": [q["quarter"] for q in quarters],
    "quarters_row": quarters_row_num,
    "key_rows": key_rows,
    "etalon_cells": {k: [c["cell"] for c in v] for k, v in found_cells.items()},
    "formulas_count": len(formulas_found),
    "formulas_sample": formulas_found[:50]  # Первые 50 формул
}

output_path = os.path.join(os.path.dirname(__file__), "data", "excel_full_analysis.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(analysis_result, f, indent=2, ensure_ascii=False, default=str)

print(f"\nПолный анализ сохранен: {output_path}")

print("\n" + "=" * 100)
print("АНАЛИЗ ЗАВЕРШЕН")
print("=" * 100)
print(f"\nНайдено:")
print(f"  - Эталонных показателей: {len(found_cells)}")
print(f"  - Формул: {len(formulas_found)}")
print(f"  - Кварталов: {len(quarters)}")
print(f"  - Ключевых строк: {sum(len(v) for v in key_rows.values())}")

