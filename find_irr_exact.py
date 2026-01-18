"""Find exact IRR value."""

import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb[wb.sheetnames[3]]  # ФМ sheet

print("=" * 100)
print("FINDING IRR (rows 370-400)")
print("=" * 100 + "\n")

for row in range(370, 401):
    print(f"Row {row}:")
    for col in range(1, 10):
        val = ws.cell(row=row, column=col).value
        col_letter = chr(64 + col)
        if val is not None:
            val_str = f"{val}" if not isinstance(val, float) or val < 100 else f"{val:,.2f}"
            print(f"  {col_letter}: {val_str}")
    print()

wb.close()

