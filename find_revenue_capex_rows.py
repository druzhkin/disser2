"""Find exact rows for Revenue and CAPEX in ФМ sheet."""

import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb[wb.sheetnames[3]]  # ФМ sheet

print("=" * 100)
print("FINDING REVENUE AND CAPEX ROWS")
print("=" * 100)

# Scan rows looking for Revenue/CAPEX labels
print("\nScanning rows 170-250 for Revenue/CAPEX labels:\n")

for row in range(170, 251):
    col_a = ws.cell(row=row, column=1).value  # Column A
    col_b = ws.cell(row=row, column=2).value  # Column B
    col_d = ws.cell(row=row, column=4).value  # Column D (description)
    col_g = ws.cell(row=row, column=7).value  # Column G (total)

    label = col_a or col_b or col_d or ""

    if label and any(keyword in str(label).lower() for keyword in
                     ["доход", "revenue", "расход", "capex", "затрат", "вложен"]):
        print(f"Row {row}:")
        print(f"  A: {col_a}")
        print(f"  B: {col_b}")
        print(f"  D: {col_d}")
        print(f"  G: {col_g}")
        print()

print("=" * 100)
print("Checking rows 180-190 in detail (seen on screenshot):")
print("=" * 100 + "\n")

for row in range(180, 191):
    print(f"Row {row}:")
    for col in range(1, 10):
        val = ws.cell(row=row, column=col).value
        col_letter = chr(64 + col)
        if val is not None:
            print(f"  {col_letter}: {val}")
    print()

print("=" * 100)
print("Scanning entire sheet for rows with large Col G values:")
print("=" * 100 + "\n")

large_g_values = []

for row in range(1, ws.max_row + 1):
    col_g = ws.cell(row=row, column=7).value

    if isinstance(col_g, (int, float)) and abs(col_g) > 1_000_000_000:
        col_a = ws.cell(row=row, column=1).value
        col_b = ws.cell(row=row, column=2).value
        col_d = ws.cell(row=row, column=4).value

        label = col_a or col_b or col_d or ""
        large_g_values.append({
            "row": row,
            "label": label,
            "value": col_g,
        })

print(f"Found {len(large_g_values)} rows with Col G > 1B:\n")

for item in large_g_values[:30]:
    print(f"Row {item['row']}: {item['label']}")
    print(f"  Value: {item['value']:,.0f} = {item['value']/1e9:.2f} млрд")

wb.close()
print("\nDone")

