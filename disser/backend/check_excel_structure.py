"""Проверка структуры Excel файла"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

try:
    # Прочитать файл
    df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

    print("=" * 60)
    print("File structure:")
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    print("=" * 60)

    # First 15 rows, first 8 columns
    print("\nFirst 15 rows, first 8 columns:")
    for idx in range(min(15, len(df))):
        row = df.iloc[idx, :8]
        print(f"Row {idx}: {[str(val)[:30] for val in row.tolist()]}")

except Exception as e:
    print(f"Ошибка: {e}")
    import traceback
    traceback.print_exc()

