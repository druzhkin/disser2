"""Сырая проверка строк 370-399"""
import pandas as pd

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\Финмодель JOIS.xlsx"

df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print("=" * 100)
print(f"СЫРЫЕ ДАННЫЕ СТРОК 370-399 (DataFrame: {df.shape[0]} x {df.shape[1]})")
print("=" * 100)

for idx in range(370, min(400, len(df))):
    row = df.iloc[idx]

    # Показать ВСЕ ячейки (первые 10 колонок)
    print(f"\n--- Row {idx+1} ---")
    for col_idx in range(min(10, len(row))):
        val = row[col_idx]
        print(f"  Col {col_idx}: {val} (type: {type(val).__name__}, na: {pd.isna(val)})")

print("\n" + "=" * 100)
print("ПРОВЕРКА КОНКРЕТНЫХ ЯЧЕЕК ИЗ СКРИНШОТА")
print("=" * 100)

# Из скриншота видно:
# Row 379 (строка 379): "Чистая прибыль (с проектным финансированием)"
# Row 380: "Доходность (IRR)"
# Row 383: "NPV"
# Row 399: "LLCR"

check_rows = [379, 380, 383, 399]

for row_num in check_rows:
    if row_num <= len(df):
        print(f"\nRow {row_num}:")
        row = df.iloc[row_num - 1]

        # Первые 5 ячеек
        for col_idx in range(min(5, len(row))):
            val = row[col_idx]
            if pd.notna(val):
                print(f"  Col {col_idx}: {val}")

