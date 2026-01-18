"""Copy Excel file from root to data folder"""
import shutil
import os

src = r"C:\Users\rodina-adm\Documents\dev\disser2"
dst = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data"

# Find Excel file in source
for file in os.listdir(src):
    if file.endswith(".xlsx") and "JOIS" in file:
        src_path = os.path.join(src, file)
        dst_path = os.path.join(dst, file)

        print(f"Source: {src_path}")
        print(f"Destination: {dst_path}")
        print(f"Source size: {os.path.getsize(src_path) / (1024*1024):.2f} MB")

        # Copy
        shutil.copy2(src_path, dst_path)

        print(f"Copied successfully!")
        print(f"Destination size: {os.path.getsize(dst_path) / (1024*1024):.2f} MB")

        # Verify
        import openpyxl
        wb = openpyxl.load_workbook(dst_path)
        ws = wb["ФМ"]
        print(f"\nVerification:")
        print(f"  Rows: {ws.max_row}")
        print(f"  Columns: {ws.max_column}")
        print(f"  Periods: {ws.max_column - 1}")

        if ws.max_column > 50:
            print(f"  ✅ Correct file (97 columns expected)")
        else:
            print(f"  ❌ Wrong file (only {ws.max_column} columns)")

        break

