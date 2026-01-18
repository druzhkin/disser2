"""Анализ ПРАВИЛЬНОГО файла из корня проекта"""
import pandas as pd
from openpyxl import load_workbook
import os

# ПРАВИЛЬНЫЙ путь - в корне проекта
file_path = os.path.join(
    os.path.dirname(__file__), "..", "..", "Финмодель JOIS.xlsx"
)

print("=" * 100)
print("АНАЛИЗ ПРАВИЛЬНОГО ФАЙЛА")
print(f"Путь: {file_path}")
print("=" * 100)

# Проверка существования
if not os.path.exists(file_path):
    print(f"\n❌ ФАЙЛ НЕ НАЙДЕН: {file_path}")
    exit(1)

print(f"\n✅ Файл найден")
print(f"Размер: {os.path.getsize(file_path) / 1024:.1f} KB")

# Получить все листы
xls = pd.ExcelFile(file_path)
print(f"\nЛистов: {len(xls.sheet_names)}")
print(f"Список: {xls.sheet_names}")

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

# Первые 30 строк
print("\nПервые 30 строк:")
for i in range(min(30, len(df_fm))):
    row = df_fm.iloc[i]
    non_empty_vals = [(col, val) for col, val in enumerate(row) if pd.notna(val)]

    if non_empty_vals:
        first_val = non_empty_vals[0][1]
        if isinstance(first_val, str):
            print(f"  Row {i+1}: {first_val[:80]}")
        else:
            print(f"  Row {i+1}: {first_val}")

# Поиск ключевых строк
print("\n" + "=" * 100)
print("ПОИСК КЛЮЧЕВЫХ ПАРАМЕТРОВ")
print("=" * 100)

keywords = [
    "Timeline", "Площадь", "Жилая", "ГФА", "CAPEX", "Revenue",
    "Доходность", "IRR", "NPV", "Чистая прибыль", "Кредит",
    "Налог", "LLCR", "DCF", "себестоимость"
]

found = {}
for keyword in keywords:
    for idx in range(len(df_fm)):
        row = df_fm.iloc[idx]
        for col, val in enumerate(row):
            if pd.notna(val) and isinstance(val, str) and keyword.lower() in val.lower():
                if keyword not in found:
                    found[keyword] = []
                found[keyword].append(f"Row {idx+1}: {val[:60]}")
                break

for keyword, matches in found.items():
    print(f"\n'{keyword}':")
    for match in matches[:3]:  # Первые 3 совпадения
        print(f"  {match}")

# Строки 370-399 (финансовые KPI)
print("\n" + "=" * 100)
print("СТРОКИ 370-399 (Финансовые KPI)")
print("=" * 100)

for idx in range(370, min(400, len(df_fm))):
    row = df_fm.iloc[idx]
    non_empty_vals = [(col, val) for col, val in enumerate(row) if pd.notna(val)]

    if non_empty_vals:
        label = non_empty_vals[0][1] if len(non_empty_vals) > 0 else None
        value = non_empty_vals[1][1] if len(non_empty_vals) > 1 else None

        if label:
            if isinstance(label, str):
                value_str = f" = {value}" if value is not None else ""
                print(f"  Row {idx+1}: {label[:60]}{value_str}")

print("\n" + "=" * 100)
print("ГОТОВО")
print("=" * 100)

