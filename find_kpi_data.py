import openpyxl
import sys

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)

# Target KPI values from screenshot:
# NPV: 2,745,916,544 = 2.746 billion
# IRR: 0.0257 (2.57%)
# Net Profit: 5,871,157,253 = 5.871 billion
# LLCR: 1.20

target_kpis = {
    2745916544: "NPV",
    5871157253: "Net Profit",
    1.20: "LLCR",
    0.0257: "IRR",
}

print("=" * 100)
print("SEARCHING FOR KPI VALUES IN ALL SHEETS")
print("=" * 100 + "\n")

found_locations = {}

for sheet_idx, sheet_name in enumerate(wb.sheetnames):
    ws = wb[sheet_name]
    print(f"Scanning sheet {sheet_idx + 1}: '{sheet_name}' ({ws.max_row} rows x {ws.max_column} cols)...")
    
    for row in range(1, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            val = ws.cell(row=row, column=col).value
            
            # Check for exact matches
            if isinstance(val, (int, float)):
                # Check if this matches any target KPI
                if val in target_kpis:
                    label = ws.cell(row=row, column=1).value
                    found_locations[f"{sheet_name}:R{row}C{col}"] = {
                        "value": val,
                        "kpi": target_kpis[val],
                        "label": label,
                    }
                    print(f"  Found {target_kpis[val]}: {val} at Row {row}, Col {col}")
                
                # Check for Revenue > 30 billion
                if val > 30_000_000_000:
                    label = ws.cell(row=row, column=1).value
                    if label and "revenue" in str(label).lower():
                        print(f"  Found REVENUE: {val:,.0f} ({val/1e9:.2f}B) at Row {row}: {label}")

print("\n" + "=" * 100)
print("Checking rows 370-400 in all sheets:")
print("=" * 100 + "\n")

for sheet_idx, sheet_name in enumerate(wb.sheetnames):
    ws = wb[sheet_name]
    if ws.max_row >= 370:
        print(f"\nSheet: '{sheet_name}'")
        for row in range(370, min(401, ws.max_row + 1)):
            col_a = ws.cell(row=row, column=1).value
            col_b = ws.cell(row=row, column=2).value
            if col_a:
                if isinstance(col_b, (int, float)):
                    if abs(col_b) > 1000:
                        print(f"  Row {row}: {col_a} = {col_b:,.0f}")
                    else:
                        print(f"  Row {row}: {col_a} = {col_b}")
                else:
                    print(f"  Row {row}: {col_a} = {col_b}")

wb.close()
print("\n" + "=" * 100)
print("DONE")
print("=" * 100)

