"""Анализ ПРАВИЛЬНОГО файла из корня проекта"""
import pandas as pd
import os

# ПРАВИЛЬНЫЙ путь - в корне проекта
file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\Финмодель JOIS.xlsx"

print("=" * 100)
print("АНАЛИЗ ПРАВИЛЬНОГО ФАЙЛА")
print(f"Путь: {file_path}")
print("=" * 100)

# Проверка существования
if not os.path.exists(file_path):
    print(f"\nФАЙЛ НЕ НАЙДЕН: {file_path}")
    exit(1)

print(f"\nФайл найден")
print(f"Размер: {os.path.getsize(file_path) / (1024*1024):.2f} MB")

# Получить все листы
xls = pd.ExcelFile(file_path)
print(f"\nЛистов: {len(xls.sheet_names)}")
print(f"Список листов:")
for i, sheet in enumerate(xls.sheet_names, 1):
    print(f"  {i}. {sheet}")

# Анализ листа "ФМ"
print("\n" + "=" * 100)
print("ЛИСТ 'ФМ'")
print("=" * 100)

df_fm = pd.read_excel(file_path, sheet_name="ФМ", header=None)
print(f"\nРазмер: {df_fm.shape[0]} rows x {df_fm.shape[1]} columns")

# Подсчет непустых строк
non_empty = 0
for idx in range(len(df_fm)):
    if df_fm.iloc[idx].notna().any():
        non_empty += 1

print(f"Непустых строк: {non_empty}")

# Первые 40 строк
print("\nПервые 40 строк:")
for i in range(min(40, len(df_fm))):
    row = df_fm.iloc[i]
    non_empty_vals = [(col, val) for col, val in enumerate(row) if pd.notna(val)]

    if non_empty_vals:
        first_val = non_empty_vals[0][1]
        if isinstance(first_val, str):
            print(f"  Row {i+1}: {first_val[:80]}")
        else:
            print(f"  Row {i+1}: {first_val}")

# Строки 370-410 (финансовые KPI из скриншота)
print("\n" + "=" * 100)
print("СТРОКИ 370-410 (Финансовые KPI)")
print("=" * 100)

for idx in range(369, min(410, len(df_fm))):
    row = df_fm.iloc[idx]
    non_empty_vals = [(col, val) for col, val in enumerate(row) if pd.notna(val)]

    if non_empty_vals and len(non_empty_vals) > 0:
        label = non_empty_vals[0][1]
        values = non_empty_vals[1:4] if len(non_empty_vals) > 1 else []

        if isinstance(label, str):
            vals_str = " | ".join([f"{v[1]}" for v in values])
            print(f"  Row {idx+1}: {label[:60]} | {vals_str if vals_str else ''}")

print("\n" + "=" * 100)
print("ГОТОВО")
print("=" * 100)
