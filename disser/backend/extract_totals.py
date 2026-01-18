"""Извлечение итоговых показателей из последнего столбца"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

print(f"File: {df.shape[0]} rows x {df.shape[1]} columns")
print()

# Ищем строки со скриншота
target_rows = [179, 180, 228, 255, 285, 286, 287, 288, 289, 290, 368, 369, 380, 381, 383]

print("ИЗВЛЕЧЕНИЕ ДАННЫХ ПО СТРОКАМ:")
print("=" * 90)

for row_num in target_rows:
    if row_num < len(df):
        label = str(df.iloc[row_num, 0])[:50] if pd.notna(df.iloc[row_num, 0]) else ""
        
        # Последний столбец (итого)
        last_col = df.iloc[row_num, -1]
        
        # Все столбцы для проверки
        all_values = df.iloc[row_num, 1:].tolist()
        
        print(f"\nRow {row_num}: {label}")
        print(f"  Last column (TOTAL): {last_col}")
        if pd.notna(last_col) and isinstance(last_col, (int, float)):
            print(f"    = {last_col:,.0f} руб = {last_col/1e6:,.1f} млн")
        print(f"  All values: {[f'{v:.0f}' if isinstance(v, (int, float)) and pd.notna(v) else str(v)[:20] for v in all_values[:5]]}")

print()
print("=" * 90)

# Специфические строки со скриншота
print("\nКЛЮЧЕВЫЕ ПОКАЗАТЕЛИ (из последнего столбца):")
print("=" * 90)

key_data = {
    180: "Расходы (CAPEX)",
    228: "Доходы (Revenue)",
    255: "Валовая прибыль",
    285: "Чистая прибыль",
    286: "Доходность (IRR)",
    288: "Cash out",
    289: "NPV"
}

for row_num, label in key_data.items():
    if row_num < len(df):
        value = df.iloc[row_num, -1]
        if pd.notna(value):
            if isinstance(value, (int, float)) and abs(value) > 1:
                print(f"{label:30} = {value:>20,.0f} руб = {value/1e6:>10,.1f} млн")
            else:
                print(f"{label:30} = {value}")

