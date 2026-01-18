"""
ПОЛНЫЙ DUMP всего Excel файла
КАЖДАЯ ячейка, КАЖДАЯ формула, ВСЯ структура
"""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ПОЛНЫЙ DUMP 'Финмодель JOIS.xlsx' - КАЖДАЯ ЯЧЕЙКА")
print("=" * 100)

# Загрузка
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

print(f"\nРазмер листа: {ws.max_row} rows x {ws.max_column} columns")

# Полный dump всех ячеек
all_cells = []
formulas_map = {}
values_map = {}

print("\nСканирование ВСЕХ ячеек...")

for row in range(1, ws.max_row + 1):
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        cell_ref = f"{get_column_letter(col)}{row}"

        if cell.value is not None:
            cell_data = {
                "cell": cell_ref,
                "row": row,
                "col": col,
                "col_letter": get_column_letter(col),
                "value": cell.value,
                "data_type": type(cell.value).__name__,
                "number_format": cell.number_format
            }

            # Если это формула
            if isinstance(cell.value, str) and cell.value.startswith('='):
                cell_data["is_formula"] = True
                cell_data["formula"] = cell.value
                formulas_map[cell_ref] = cell.value
            else:
                cell_data["is_formula"] = False

            # Если это число
            if isinstance(cell.value, (int, float)):
                cell_data["numeric_value"] = float(cell.value)
                values_map[cell_ref] = float(cell.value)

            all_cells.append(cell_data)

print(f"Найдено непустых ячеек: {len(all_cells)}")
print(f"Из них формул: {len(formulas_map)}")
print(f"Из них чисел: {len(values_map)}")

# Группировка по строкам
print("\n" + "=" * 100)
print("СТРУКТУРА ПО СТРОКАМ (строки с данными)")
print("=" * 100)

rows_with_data = {}
for cell in all_cells:
    row_num = cell["row"]
    if row_num not in rows_with_data:
        rows_with_data[row_num] = []
    rows_with_data[row_num].append(cell)

# Вывод первых 50 строк с данными
print("\nПервые 50 строк с данными:")
for row_num in sorted(rows_with_data.keys())[:50]:
    cells = rows_with_data[row_num]

    # Первая ячейка (обычно метка)
    first_cell = next((c for c in cells if c["col"] == 1), None)
    label = first_cell["value"][:60] if first_cell and isinstance(first_cell["value"], str) else ""

    # Числовые значения
    numeric_cells = [c for c in cells if isinstance(c["value"], (int, float))]

    if numeric_cells:
        print(f"\nRow {row_num}: {label}")
        print(f"  Ячеек с данными: {len(cells)} | Числовых: {len(numeric_cells)}")

        # Показать первые 5 значений
        for c in numeric_cells[:5]:
            val_str = f"{c['numeric_value']:,.0f}" if abs(c['numeric_value']) > 1 else f"{c['numeric_value']:.4f}"
            formula_str = f" = {c.get('formula', '')[:40]}" if c.get('is_formula') else ""
            print(f"    {c['cell']}: {val_str}{formula_str}")

# Поиск больших чисел (эталонные показатели)
print("\n" + "=" * 100)
print("БОЛЬШИЕ ЧИСЛА (> 1 млн)")
print("=" * 100)

large_numbers = [(ref, val) for ref, val in values_map.items() if abs(val) > 1_000_000]
large_numbers.sort(key=lambda x: abs(x[1]), reverse=True)

print(f"\nНайдено больших чисел: {len(large_numbers)}")
print("\nТоп-50 самых больших:")
for ref, val in large_numbers[:50]:
    cell_info = next((c for c in all_cells if c["cell"] == ref), None)
    if cell_info:
        print(f"{ref}: {val:>20,.0f} = {val/1e6:>12,.2f} млн")
        if cell_info.get("is_formula"):
            print(f"       Formula: {cell_info['formula'][:60]}")

# Все формулы (первые 100)
print("\n" + "=" * 100)
print("ВСЕ ФОРМУЛЫ (первые 100)")
print("=" * 100)

formulas_list = list(formulas_map.items())
print(f"\nВсего формул: {len(formulas_list)}")
print("\nПримеры:")
for ref, formula in formulas_list[:100]:
    print(f"{ref}: {formula[:80]}")

# Сохранение ПОЛНОГО DUMP в JSON
print("\n" + "=" * 100)
print("СОХРАНЕНИЕ ПОЛНОГО DUMP")
print("=" * 100)

dump_data = {
    "file": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "dimensions": {
        "rows": ws.max_row,
        "columns": ws.max_column
    },
    "total_cells": len(all_cells),
    "total_formulas": len(formulas_map),
    "total_numbers": len(values_map),
    "all_cells": all_cells,
    "formulas": formulas_map,
    "large_numbers": {ref: val for ref, val in large_numbers[:100]},
    "rows_structure": {
        str(row_num): [c["cell"] for c in cells]
        for row_num, cells in list(rows_with_data.items())[:100]
    }
}

output_path = os.path.join(os.path.dirname(__file__), "data", "excel_complete_dump.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(dump_data, f, indent=2, ensure_ascii=False, default=str)

print(f"\nПолный dump сохранен: {output_path}")
print(f"Размер файла: {os.path.getsize(output_path) / 1024:.1f} KB")

# Отдельный файл для читабельного отчета
print("\n" + "=" * 100)
print("СОЗДАНИЕ ЧИТАБЕЛЬНОГО ОТЧЕТА")
print("=" * 100)

report_lines = []
report_lines.append("=" * 100)
report_lines.append("ФИНМОДЕЛЬ JOIS - ПОЛНАЯ СТРУКТУРА")
report_lines.append("=" * 100)
report_lines.append("")
report_lines.append(f"Размер: {ws.max_row} rows x {ws.max_column} columns")
report_lines.append(f"Непустых ячеек: {len(all_cells)}")
report_lines.append(f"Формул: {len(formulas_map)}")
report_lines.append(f"Числовых значений: {len(values_map)}")
report_lines.append("")

# Структура по строкам
report_lines.append("=" * 100)
report_lines.append("СТРУКТУРА ПО СТРОКАМ (все строки с данными)")
report_lines.append("=" * 100)

for row_num in sorted(rows_with_data.keys()):
    cells = rows_with_data[row_num]

    first_cell = next((c for c in cells if c["col"] == 1), None)
    label = first_cell["value"][:80] if first_cell and isinstance(first_cell["value"], str) else ""

    numeric_cells = [c for c in cells if isinstance(c["value"], (int, float))]

    if label or numeric_cells:
        report_lines.append("")
        report_lines.append(f"Row {row_num}: {label}")

        if numeric_cells:
            report_lines.append(f"  Числовых значений: {len(numeric_cells)}")
            for c in numeric_cells:
                val_str = f"{c['numeric_value']:,.2f}" if abs(c['numeric_value']) < 1000 else f"{c['numeric_value']:,.0f}"
                formula_str = f" = {c.get('formula', '')[:50]}" if c.get('is_formula') else ""
                report_lines.append(f"    {c['cell']}: {val_str}{formula_str}")

report_path = os.path.join(os.path.dirname(__file__), "data", "excel_structure_report.txt")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print(f"\nЧитабельный отчет сохранен: {report_path}")

print("\n" + "=" * 100)
print("DUMP ЗАВЕРШЕН")
print("=" * 100)
print("\nСоздано файлов:")
print(f"  1. {output_path} - JSON с полными данными")
print(f"  2. {report_path} - Текстовый отчет для чтения")

