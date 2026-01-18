"""Проверка формул в Excel файле"""
import openpyxl
import os

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"

print("=" * 100)
print("ПРОВЕРКА ФОРМУЛ В EXCEL")
print("=" * 100)

# Загрузка С ФОРМУЛАМИ (data_only=False)
wb = openpyxl.load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

print(f"\nЛист: {ws.max_row} rows x {ws.max_column} columns")

# Проверить KPI ячейки - есть ли там формулы?
kpi_cells = {
    "Net Profit (Row 379, Col G)": (379, 7),
    "IRR (Row 380, Col G)": (380, 7),
    "NPV (Row 383, Col G)": (383, 7),
    "LLCR (Row 399, Col G)": (399, 7),
    "Revenue (Row 228, Col G)": (228, 7),
    "CAPEX (Row 180, Col G)": (180, 7),
}

print("\n" + "=" * 100)
print("KPI ЯЧЕЙКИ - ФОРМУЛЫ")
print("=" * 100)

for name, (row, col) in kpi_cells.items():
    cell = ws.cell(row=row, column=col)

    print(f"\n{name}:")
    print(f"  Значение: {cell.value}")

    # Проверить это формула или значение?
    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  ✓ ФОРМУЛА: {cell.value[:200]}")
    else:
        print(f"  ✗ НЕТ ФОРМУЛЫ (просто значение)")

# Проверить строки с периодами - есть ли формулы?
print("\n" + "=" * 100)
print("ПЕРИОДИЧЕСКИЕ ДАННЫЕ - ФОРМУЛЫ")
print("=" * 100)

# Revenue Row 228, первые 5 периодов (колонки L, M, N, O, P = 12, 13, 14, 15, 16)
print("\nRevenue (Row 228, первые 5 периодов):")
for col in range(12, 17):
    cell = ws.cell(row=228, column=col)
    col_letter = openpyxl.utils.get_column_letter(col)

    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  {col_letter}228: ФОРМУЛА = {cell.value[:100]}")
    else:
        print(f"  {col_letter}228: ЗНАЧЕНИЕ = {cell.value}")

# CAPEX Row 180
print("\nCAPEX (Row 180, первые 5 периодов):")
for col in range(12, 17):
    cell = ws.cell(row=180, column=col)
    col_letter = openpyxl.utils.get_column_letter(col)

    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  {col_letter}180: ФОРМУЛА = {cell.value[:100]}")
    else:
        print(f"  {col_letter}180: ЗНАЧЕНИЕ = {cell.value}")

# Поиск ЛЮБЫХ формул в интересующих строках
print("\n" + "=" * 100)
print("ПОИСК ФОРМУЛ В СТРОКАХ 180, 228, 379, 380, 383, 399")
print("=" * 100)

for row in [180, 228, 379, 380, 383, 399]:
    formulas_found = []
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        if isinstance(cell.value, str) and cell.value.startswith('='):
            col_letter = openpyxl.utils.get_column_letter(col)
            formulas_found.append(f"{col_letter}{row}: {cell.value[:80]}")

    if formulas_found:
        print(f"\nRow {row}: Найдено {len(formulas_found)} формул:")
        for f in formulas_found[:5]:  # Первые 5
            print(f"  {f}")
    else:
        print(f"\nRow {row}: Формул НЕ НАЙДЕНО")

wb.close()

print("\n" + "=" * 100)
print("ГОТОВО")
print("=" * 100)

