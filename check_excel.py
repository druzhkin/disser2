import openpyxl

file1 = r"C:\Users\rodina-adm\Documents\dev\disser2\Финмодель JOIS.xlsx"
file2 = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"

print("=" * 80)
print("FILE 1 (Root):")
print("=" * 80)

try:
    wb1 = openpyxl.load_workbook(file1)
    print(f"Sheets: {len(wb1.sheetnames)}")
    print(f"Sheet names: {wb1.sheetnames[:3]}...")

    if "FM" in wb1.sheetnames or any("FM" in s.lower() for s in wb1.sheetnames):
        fm_sheet = [s for s in wb1.sheetnames if "FM" in s.lower()][0] if any("FM" in s.lower() for s in wb1.sheetnames) else None
        if fm_sheet:
            ws = wb1[fm_sheet]
            print(f"FM sheet: {ws.max_row} rows x {ws.max_column} cols")
    wb1.close()
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 80)
print("FILE 2 (backend/data):")
print("=" * 80)

try:
    wb2 = openpyxl.load_workbook(file2)
    print(f"Sheets: {len(wb2.sheetnames)}")
    print(f"Sheet names: {wb2.sheetnames[:3]}...")

    if "FM" in wb2.sheetnames or any("FM" in s.lower() for s in wb2.sheetnames):
        fm_sheet = [s for s in wb2.sheetnames if "FM" in s.lower()][0] if any("FM" in s.lower() for s in wb2.sheetnames) else None
        if fm_sheet:
            ws = wb2[fm_sheet]
            print(f"FM sheet: {ws.max_row} rows x {ws.max_column} cols")
    wb2.close()
except Exception as e:
    print(f"Error: {e}")

print("\n[OK] Files checked")

