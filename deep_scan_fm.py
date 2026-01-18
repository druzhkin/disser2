import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)

ws = wb[wb.sheetnames[3]]  # ФМ sheet

print("=" * 100)
print("DEEP SCAN: Looking for all KPI values")
print("=" * 100)

# Target values
targets = {
    5871157253.144055: "NET_PROFIT",
    2745916544: "NPV",
    1.20: "LLCR",
    0.0257: "IRR",
}

print("\nSearching in entire sheet...\n")

for row in range(1, ws.max_row + 1):
    for col in range(1, min(50, ws.max_column + 1)):
        val = ws.cell(row=row, column=col).value
        
        if val is not None:
            # Check for direct matches
            for target_val, kpi_name in targets.items():
                if isinstance(val, float):
                    if abs(val - target_val) < 1000:  # Allow small tolerance
                        label = ws.cell(row=row, column=1).value or f"(Col {col})"
                        print(f"FOUND {kpi_name}: {val:,.2f} at Row {row}, Col {col}")
                        print(f"  Context: {label}")
            
            # Also find large numbers (>1B)
            if isinstance(val, float) and 1_000_000_000 < val < 10_000_000_000:
                if row < 50:  # First 50 rows
                    label = ws.cell(row=row, column=1).value or f"(Col {col})"
                    print(f"Row {row}, Col {col}: {val:,.0f} - {label}")

print("\n" + "=" * 100)
print("Checking specific rows (1-30) column by column:")
print("=" * 100 + "\n")

for row in range(1, 31):
    row_data = []
    for col in range(1, 10):
        val = ws.cell(row=row, column=col).value
        if val is not None:
            row_data.append(f"C{col}:{val}")
    
    if row_data:
        print(f"Row {row}: {', '.join(row_data)}")

wb.close()
print("\nDone")

