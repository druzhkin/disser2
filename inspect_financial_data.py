import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)

print("=" * 100)
print("Sheet 2: 'Прогноз операций' (346 rows, 18 cols)")
print("=" * 100 + "\n")

ws = wb[wb.sheetnames[1]]

# Find rows with large numbers
print("Scanning for rows with large numbers (>100M)...\n")

for row in range(1, min(50, ws.max_row + 1)):
    label = ws.cell(row=row, column=1).value
    col_a = ws.cell(row=row, column=1).value
    col_b = ws.cell(row=row, column=2).value
    
    if isinstance(col_b, (int, float)) and abs(col_b) > 100_000_000:
        print(f"Row {row}: {label} = {col_b:,.0f}")

print("\n" + "=" * 100)
print("Checking rows 370-400 for KPI...")
print("=" * 100 + "\n")

ws = wb[wb.sheetnames[1]]  # "Прогноз операций"
for row in range(370, min(401, ws.max_row + 1)):
    col_a = ws.cell(row=row, column=1).value
    col_b = ws.cell(row=row, column=2).value
    
    if col_a:
        print(f"Row {row}: {col_a} = {col_b}")

print("\n" + "=" * 100)
print("Checking last sheet: 'Сценарий_35000_код Раздача_БАЗА'")
print("=" * 100 + "\n")

# Check last sheet (which might be the actual financial model)
last_sheet = wb[wb.sheetnames[-1]]
print(f"Sheet: {wb.sheetnames[-1]}")
print(f"Size: {last_sheet.max_row} x {last_sheet.max_column}")

# Print first 30 rows
for row in range(1, min(31, last_sheet.max_row + 1)):
    col_a = last_sheet.cell(row=row, column=1).value
    col_b = last_sheet.cell(row=row, column=2).value
    if col_a:
        val_str = f" = {col_b}" if col_b else ""
        print(f"Row {row}: {col_a}{val_str}")

wb.close()
print("\nDone")

