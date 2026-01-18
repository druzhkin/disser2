"""Check timeline structure in FM sheet."""

import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb[wb.sheetnames[3]]  # ФМ sheet

print("=" * 100)
print("TIMELINE STRUCTURE (Row 4)")
print("=" * 100 + "\n")

# Print row 4 from column A to Z
print("Row 4 (headers):")
for col in range(1, 40):
    val = ws.cell(row=4, column=col).value
    col_letter = chr(64 + col)
    if val:
        print(f"  {col_letter}: {val}")

print("\n" + "=" * 100)
print("Period data starts at which column?")
print("=" * 100 + "\n")

# Check row 11 (has period numbers "1", "2", "3", etc from screenshot)
print("Row 11 (period numbers):")
for col in range(1, 40):
    val = ws.cell(row=11, column=col).value
    col_letter = chr(64 + col)
    if val is not None:
        print(f"  {col_letter}: {val}")

print("\n" + "=" * 100)
print("Count non-empty cells in row 11 from column M onwards")
print("=" * 100 + "\n")

period_count = 0
for col in range(13, 150):  # Start from M (13)
    val = ws.cell(row=11, column=col).value
    if val is not None:
        period_count += 1
    else:
        if period_count > 10:  # If we found many periods, stop after first empty
            break

print(f"Period count (from Row 11, Col M onwards): {period_count}")

# Also check actual first and last period columns
print("\nFirst 10 periods in Row 11:")
for col in range(13, 23):
    val = ws.cell(row=11, column=col).value
    col_letter = chr(64 + col)
    print(f"  {col_letter}: {val}")

print("\nLast 5 periods in Row 11:")
for col in range(145, 150):
    val = ws.cell(row=11, column=col).value
    col_letter = chr(64 + col)
    print(f"  {col_letter}: {val}")

wb.close()
print("\nDone")

