"""ПОЛНОЕ сканирование листа ФМ - ВСЕ 399 строк"""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ПОЛНОЕ СКАНИРОВАНИЕ ЛИСТА 'ФМ' - ВСЕ 399 СТРОК")
print("=" * 100)

# Загрузка с формулами
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

# Загрузка со значениями
wb_values = load_workbook(file_path, data_only=True)
ws_values = wb_values["ФМ"]

print(f"\nРазмер: {ws.max_row} rows x {ws.max_column} columns")

# Сканирование ВСЕХ строк
all_rows = {}
formulas_count = 0
cells_with_data = 0

for row in range(1, ws.max_row + 1):
    row_data = {
        "row": row,
        "label": None,
        "cells": {},
        "has_formula": False,
        "has_numbers": False
    }

    # Первая колонка - метка
    label_cell = ws.cell(row=row, column=1)
    if label_cell.value:
        row_data["label"] = str(label_cell.value)[:100]

    # Все остальные колонки
    for col in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col)

        # Формула
        cell_formula = ws.cell(row=row, column=col)
        # Значение
        cell_value = ws_values.cell(row=row, column=col)

        if cell_formula.value or cell_value.value:
            cells_with_data += 1

            cell_info = {}

            # Формула
            if cell_formula.value and isinstance(cell_formula.value, str) and cell_formula.value.startswith('='):
                cell_info["formula"] = cell_formula.value[:100]
                row_data["has_formula"] = True
                formulas_count += 1

            # Значение
            if cell_value.value is not None:
                if isinstance(cell_value.value, (int, float)):
                    cell_info["value"] = float(cell_value.value)
                    row_data["has_numbers"] = True
                else:
                    cell_info["value"] = str(cell_value.value)[:50]

            if cell_info:
                row_data["cells"][col_letter] = cell_info

    # Сохранить строку если есть данные
    if row_data["label"] or row_data["cells"]:
        all_rows[row] = row_data

print(f"\nСтрок с данными: {len(all_rows)}")
print(f"Ячеек с данными: {cells_with_data}")
print(f"Формул: {formulas_count}")

# Вывод ВСЕХ строк
print("\n" + "=" * 100)
print("ВСЕ СТРОКИ С ДАННЫМИ")
print("=" * 100)

for row_num in sorted(all_rows.keys()):
    row_data = all_rows[row_num]

    if row_data["label"] or row_data["has_numbers"] or row_data["has_formula"]:
        print(f"\nRow {row_num}: {row_data['label'] or '(без метки)'}")

        if row_data["has_formula"]:
            print("  [ФОРМУЛЫ]")
        if row_data["has_numbers"]:
            print("  [ЧИСЛА]")

        # Показать первые 5 ячеек
        cells_items = list(row_data["cells"].items())[:5]
        for col_letter, cell_info in cells_items:
            if "formula" in cell_info:
                print(f"    {col_letter}: {cell_info['formula']}")
            elif "value" in cell_info:
                val = cell_info["value"]
                if isinstance(val, float):
                    if abs(val) > 1000:
                        print(f"    {col_letter}: {val:,.0f}")
                    else:
                        print(f"    {col_letter}: {val:.2f}")
                else:
                    print(f"    {col_letter}: {val}")

# Сохранение полного дампа
output_path = os.path.join(os.path.dirname(__file__), "data", "fm_full_dump.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(all_rows, f, indent=2, ensure_ascii=False, default=str)

print("\n" + "=" * 100)
print(f"ПОЛНЫЙ DUMP СОХРАНЕН: {output_path}")
print("=" * 100)
print(f"\nВсего строк: {len(all_rows)}")
print(f"Формул: {formulas_count}")

