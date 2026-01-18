import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)

print("All sheets:")
for i, sheet_name in enumerate(wb.sheetnames):
    ws = wb[sheet_name]
    print(f"{i+1}. '{sheet_name}': {ws.max_row} rows x {ws.max_column} cols")

print("\n" + "=" * 80)
print("Checking first sheet in detail...")
print("=" * 80 + "\n")

ws = wb[wb.sheetnames[0]]
print(f"Sheet: {wb.sheetnames[0]}")
print(f"Size: {ws.max_row} x {ws.max_column}")

# Print first 20 rows
for row in range(1, min(21, ws.max_row + 1)):
    cell_a = ws.cell(row=row, column=1).value
    cell_b = ws.cell(row=row, column=2).value
    print(f"Row {row}: {cell_a} | {cell_b}")

wb.close()
print("\nDone")

