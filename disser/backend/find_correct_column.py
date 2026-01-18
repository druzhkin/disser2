"""Поиск правильного столбца с итоговыми данными"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print(f"File: {df.shape[0]} rows x {df.shape[1]} columns")
print()

# Строки, которые мы знаем (из скриншота)
test_rows = [180, 228, 289]

# Ищем столбец с суммарными данными
print("Поиск столбца с итоговыми значениями:")
print("=" * 80)

for col_idx in range(df.shape[1]):
    values = []
    for row_idx in test_rows:
        if row_idx < len(df):
            val = df.iloc[row_idx, col_idx]
            if pd.notna(val) and isinstance(val, (int, float)) and abs(val) > 1000000:
                values.append((row_idx, val))

    if len(values) >= 2:
        print(f"\nСтолбец {col_idx} (Excel: {chr(65+col_idx)}):")
        for row_idx, val in values:
            print(f"  Row {row_idx}: {val:,.0f} руб = {val/1e6:,.1f} млн")

# Проверка строки 180 по всем столбцам
print("\n" + "=" * 80)
print("Строка 180 (CAPEX) по всем столбцам:")
print("=" * 80)
row_180 = df.iloc[180, :].tolist()
for i, val in enumerate(row_180):
    if pd.notna(val):
        print(f"  Column {i} ({chr(65+i) if i < 26 else '?'}): {val}")

