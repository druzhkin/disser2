"""Проверка ВСЕХ листов в файле Excel"""
import pandas as pd
from openpyxl import load_workbook
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ПРОВЕРКА ВСЕХ ЛИСТОВ")
print("=" * 100)

# Openpyxl
wb = load_workbook(file_path, data_only=False)
print(f"\nВсе листы в файле: {wb.sheetnames}")
print(f"Количество листов: {len(wb.sheetnames)}")

# Проверка каждого листа
for sheet_name in wb.sheetnames:
    print("\n" + "=" * 100)
    print(f"ЛИСТ: {sheet_name}")
    print("=" * 100)

    ws = wb[sheet_name]
    print(f"Размер: {ws.max_row} rows x {ws.max_column} columns")

    # Поиск больших чисел
    large_numbers = []
    for row in range(1, min(ws.max_row + 1, 500)):  # Первые 500 строк
        for col in range(1, min(ws.max_column + 1, 30)):  # Первые 30 столбцов
            cell = ws.cell(row=row, column=col)
            if isinstance(cell.value, (int, float)) and abs(cell.value) > 10_000_000:
                large_numbers.append({
                    "cell": f"{cell.column_letter}{row}",
                    "value": cell.value
                })

    if large_numbers:
        print(f"\n✅ Найдено больших чисел (>10 млн): {len(large_numbers)}")
        print("\nПервые 20:")
        for item in large_numbers[:20]:
            print(f"  {item['cell']}: {item['value']:>20,.0f} = {item['value']/1e6:>10,.1f} млн")
    else:
        print("\n❌ Больших чисел не найдено")

        # Показать примеры данных
        print("\nПримеры данных (первые 10 строк, 5 столбцов):")
        for row in range(1, min(11, ws.max_row + 1)):
            row_data = []
            for col in range(1, min(6, ws.max_column + 1)):
                cell = ws.cell(row=row, column=col)
                val_str = str(cell.value)[:20] if cell.value is not None else "None"
                row_data.append(val_str)
            print(f"  Row {row}: {row_data}")

print("\n" + "=" * 100)
print("ПРОВЕРКА ЗАВЕРШЕНА")
print("=" * 100)

