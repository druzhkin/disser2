"""Find real number of columns with data"""
import openpyxl
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

wb = openpyxl.load_workbook(file_path, read_only=False)
ws = wb["ФМ"]

print("=" * 100)
print("ПОИСК РЕАЛЬНЫХ КОЛОНОК")
print("=" * 100)

# Найти последнюю непустую колонку
last_col = 0
for row in range(1, min(50, ws.max_row + 1)):  # Проверить первые 50 строк
    for col in range(1, 200):  # Проверить до 200 колонок
        cell = ws.cell(row=row, column=col)
        if cell.value is not None:
            last_col = max(last_col, col)

print(f"\nМаксимальная колонка с данными: {last_col}")
print(f"Периодов: {last_col - 1}")  # -1 потому что первая колонка - это метки

# Проверить Row 10 (Timeline - кварталы)
print("\nRow 10 (Timeline):")
for col in range(1, min(last_col + 5, 200)):
    cell = ws.cell(row=10, column=col)
    if cell.value:
        print(f"  Column {col}: {cell.value}")

# Проверить Row 379 (Чистая прибыль)
print("\nRow 379 (Чистая прибыль):")
row_379_values = []
for col in range(1, min(last_col + 5, 200)):
    cell = ws.cell(row=379, column=col)
    if cell.value is not None:
        row_379_values.append((col, cell.value))
        if len(row_379_values) <= 10:  # Первые 10
            print(f"  Column {col}: {cell.value}")

print(f"\nRow 379 всего значений: {len(row_379_values)}")

# Проверить Row 383 (NPV)
print("\nRow 383 (NPV):")
for col in range(1, min(10, last_col + 1)):
    cell = ws.cell(row=383, column=col)
    if cell.value is not None:
        print(f"  Column {col}: {cell.value}")

# Проверить Row 399 (LLCR)
print("\nRow 399 (LLCR):")
for col in range(1, min(10, last_col + 1)):
    cell = ws.cell(row=399, column=col)
    if cell.value is not None:
        print(f"  Column {col}: {cell.value}")

print("\n" + "=" * 100)
print(f"ИТОГО: {last_col} колонок, {last_col - 1} периодов")
print("=" * 100)

