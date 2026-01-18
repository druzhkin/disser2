"""Find exact KPI rows (NPV, IRR, LLCR, Net Profit)."""

import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb[wb.sheetnames[3]]  # ФМ sheet

print("=" * 100)
print("FINDING KPI ROWS")
print("=" * 100)

# Target KPI values from screenshot
targets = {
    "NET_PROFIT": 5871157253.144055,
    "NPV": 2745916544,
    "IRR": 0.0257,
    "LLCR": 1.20,
}

print("\nScanning entire sheet for KPI values:\n")

found_kpis = {}

for row in range(1, ws.max_row + 1):
    for col in range(1, 20):
        val = ws.cell(row=row, column=col).value

        if val is not None and isinstance(val, float):
            # Check Net Profit (5.871B)
            if abs(val - targets["NET_PROFIT"]) < 1_000_000:
                label_a = ws.cell(row=row, column=1).value
                label_d = ws.cell(row=row, column=4).value
                print(f"FOUND NET_PROFIT: {val:,.2f} at Row {row}, Col {chr(64+col)}")
                print(f"  Label: {label_a or label_d}")
                found_kpis["NET_PROFIT"] = (row, col, val)

            # Check NPV (2.746B)
            elif abs(val - targets["NPV"]) < 1_000_000:
                label_a = ws.cell(row=row, column=1).value
                label_d = ws.cell(row=row, column=4).value
                print(f"FOUND NPV: {val:,.2f} at Row {row}, Col {chr(64+col)}")
                print(f"  Label: {label_a or label_d}")
                found_kpis["NPV"] = (row, col, val)

            # Check IRR (0.0257 or 2.57%)
            elif abs(val - targets["IRR"]) < 0.001:
                label_a = ws.cell(row=row, column=1).value
                label_d = ws.cell(row=row, column=4).value
                print(f"FOUND IRR: {val:.4f} ({val*100:.2f}%) at Row {row}, Col {chr(64+col)}")
                print(f"  Label: {label_a or label_d}")
                found_kpis["IRR"] = (row, col, val)

            # Check LLCR (1.20)
            elif abs(val - targets["LLCR"]) < 0.01 and 0.5 < val < 5:  # LLCR is typically between 0.5 and 5
                label_a = ws.cell(row=row, column=1).value
                label_d = ws.cell(row=row, column=4).value
                if not (label_a or label_d) or any(kw in str(label_a or label_d).lower() for kw in ["llcr", "loss", "cover"]):
                    print(f"FOUND LLCR: {val:.4f} at Row {row}, Col {chr(64+col)}")
                    print(f"  Label: {label_a or label_d}")
                    found_kpis["LLCR"] = (row, col, val)

print("\n" + "=" * 100)
print("Summary of found KPIs:")
print("=" * 100)

for kpi_name, (row, col, val) in found_kpis.items():
    col_letter = chr(64 + col)
    print(f"{kpi_name}: Row {row}, Col {col_letter} = {val}")

# Also check rows 1-100 for any KPI labels in columns A/B/D
print("\n" + "=" * 100)
print("Checking rows 1-100 for KPI labels:")
print("=" * 100 + "\n")

kpi_keywords = ["npv", "irr", "llcr", "чистая прибыль", "net profit", "прибыль"]

for row in range(1, 101):
    for col in [1, 2, 4]:
        label = ws.cell(row=row, column=col).value
        if label and any(kw in str(label).lower() for kw in kpi_keywords):
            val_g = ws.cell(row=row, column=7).value
            print(f"Row {row}, Col {chr(64+col)}: {label} = {val_g}")

wb.close()
print("\nDone")

