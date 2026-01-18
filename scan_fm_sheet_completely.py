import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)

print("=" * 100)
print("COMPLETE SCAN OF 'ФМ' SHEET (Sheet 4)")
print("=" * 100)

# Sheet 4 is "ФМ"
ws = wb[wb.sheetnames[3]]  # Index 3 = Sheet 4
print(f"Sheet: {wb.sheetnames[3]}")
print(f"Size: {ws.max_row} x {ws.max_column}")

# Check if data exists at all
has_data = False
data_locations = []

for row in range(1, min(100, ws.max_row + 1)):
    for col in range(1, min(20, ws.max_column + 1)):
        val = ws.cell(row=row, column=col).value
        if val is not None:
            has_data = True
            if isinstance(val, (int, float)) and abs(val) > 100_000:
                data_locations.append((row, col, val))

if has_data:
    print("Sheet has data!")
    print(f"\nFirst 20 rows with any data:\n")
    count = 0
    for row in range(1, ws.max_row + 1):
        row_has_data = False
        for col in range(1, ws.max_column + 1):
            if ws.cell(row=row, column=col).value is not None:
                row_has_data = True
                break
        
        if row_has_data:
            print(f"Row {row}:")
            for col in range(1, 15):
                val = ws.cell(row=row, column=col).value
                if val is not None:
                    print(f"  Col {col}: {val}")
            count += 1
            if count >= 20:
                break
else:
    print("\nSheet ФМ is EMPTY!")
    print("\nLooking for KPI values in OTHER sheets...")
    
    for sheet_idx, sheet_name in enumerate(wb.sheetnames):
        ws_temp = wb[sheet_name]
        
        # Check if this sheet has large numbers
        for row in range(1, min(400, ws_temp.max_row + 1)):
            for col in range(1, ws_temp.max_column + 1):
                val = ws_temp.cell(row=row, column=col).value
                if isinstance(val, float) and 2_000_000_000 < val < 10_000_000_000:
                    label = ws_temp.cell(row=row, column=1).value
                    print(f"\nSheet {sheet_idx + 1} '{sheet_name}', Row {row}: {val:,.0f} ({label})")

wb.close()
print("\nDone")

