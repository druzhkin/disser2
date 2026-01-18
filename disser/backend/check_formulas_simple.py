"""Проверка формул в Excel"""
import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"

wb = openpyxl.load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

print("=" * 80)
print("ФОРМУЛЫ В KPI (Column G)")
print("=" * 80)

kpi_rows = {
    379: "Net Profit",
    380: "IRR",
    383: "NPV",
    399: "LLCR",
    228: "Revenue",
    180: "CAPEX",
}

for row, name in kpi_rows.items():
    cell = ws.cell(row=row, column=7)  # Column G
    print(f"\nRow {row} ({name}):")
    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  FORMULA: {cell.value}")
    else:
        print(f"  VALUE: {cell.value}")

print("\n" + "=" * 80)
print("ПЕРИОДИЧЕСКИЕ ДАННЫЕ (первые 3 периода)")
print("=" * 80)

# Row 379 (Net Profit) - периоды L, M, N (колонки 12, 13, 14)
print("\nNet Profit периоды (Row 379, Cols L-N):")
for col in range(12, 15):
    cell = ws.cell(row=379, column=col)
    col_letter = openpyxl.utils.get_column_letter(col)
    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  {col_letter}: {cell.value[:100]}")
    else:
        print(f"  {col_letter}: {cell.value}")

# Row 228 (Revenue)
print("\nRevenue периоды (Row 228, Cols L-N):")
for col in range(12, 15):
    cell = ws.cell(row=228, column=col)
    col_letter = openpyxl.utils.get_column_letter(col)
    if isinstance(cell.value, str) and cell.value.startswith('='):
        print(f"  {col_letter}: {cell.value[:100]}")
    else:
        print(f"  {col_letter}: {cell.value}")

wb.close()

