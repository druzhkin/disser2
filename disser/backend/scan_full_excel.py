"""
ПОЛНОЕ СКАНИРОВАНИЕ Excel файла - ВСЕ листы, ВСЕ ячейки
"""
import pandas as pd
from openpyxl import load_workbook
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ПОЛНОЕ СКАНИРОВАНИЕ EXCEL ФАЙЛА")
print("=" * 100)

# Загрузка
xls = pd.ExcelFile(file_path)
print(f"\nВсе листы: {xls.sheet_names}")
print(f"Количество: {len(xls.sheet_names)}")

# Сканирование каждого листа
for sheet_name in xls.sheet_names:
    print("\n" + "=" * 100)
    print(f"ЛИСТ: {sheet_name}")
    print("=" * 100)

    # Pandas
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None)
    print(f"\nРазмер (Pandas): {df.shape[0]} rows x {df.shape[1]} columns")

    # Openpyxl
    wb = load_workbook(file_path, data_only=True)
    ws = wb[sheet_name]
    print(f"Размер (Openpyxl): {ws.max_row} rows x {ws.max_column} columns")

    # Подсчет непустых ячеек
    non_empty_count = 0
    for row in range(1, min(ws.max_row + 1, 500)):
        for col in range(1, min(ws.max_column + 1, 50)):
            cell = ws.cell(row=row, column=col)
            if cell.value is not None:
                non_empty_count += 1

    print(f"Непустых ячеек (первые 500x50): {non_empty_count}")

    # Показать первые 30 строк
    print("\nПервые 30 строк:")
    for idx in range(min(30, len(df))):
        row_data = df.iloc[idx].tolist()
        # Показать только первые 6 значений
        row_str = " | ".join([str(v)[:30] if pd.notna(v) else "N/A" for v in row_data[:6]])
        print(f"  Row {idx+1}: {row_str}")

    # Поиск строк с большими числами
    print("\nПоиск больших чисел (> 100 тыс):")
    found_rows = []
    for idx in range(len(df)):
        row_data = df.iloc[idx]
        for val in row_data:
            if isinstance(val, (int, float)) and abs(val) > 100_000:
                found_rows.append(idx + 1)
                break

    if found_rows:
        print(f"Найдено строк с большими числами: {len(found_rows)}")
        print(f"Номера строк: {found_rows[:20]}")
    else:
        print("Больших чисел не найдено")

print("\n" + "=" * 100)
print("СКАНИРОВАНИЕ ЗАВЕРШЕНО")
print("=" * 100)

