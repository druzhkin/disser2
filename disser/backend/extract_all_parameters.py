"""
ИЗВЛЕЧЕНИЕ ВСЕХ ПАРАМЕТРОВ из Excel файла
КАЖДАЯ строка, КАЖДЫЙ параметр, ВСЯ структура
"""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ИЗВЛЕЧЕНИЕ ВСЕХ ПАРАМЕТРОВ 'Финмодель JOIS.xlsx'")
print("=" * 100)

# Загрузка с formulas
wb = load_workbook(file_path, data_only=False)
ws = wb["ФМ"]

# Загрузка с values
wb_values = load_workbook(file_path, data_only=True)
ws_values = wb_values["ФМ"]

print(f"\nРазмер листа: {ws.max_row} rows x {ws.max_column} columns")

# Сканирование ВСЕ СТРОКИ
print("\n" + "=" * 100)
print("ВСЕ СТРОКИ С ДАННЫМИ")
print("=" * 100)

all_parameters = {}

for row in range(1, ws.max_row + 1):
    # Первая ячейка (метка)
    label_cell = ws.cell(row=row, column=1)
    label = label_cell.value

    if label is None:
        continue

    label_str = str(label).strip()

    # Собрать все данные из этой строки
    row_data = {
        "row": row,
        "label": label_str,
        "values": {},
        "formulas": {},
        "total": None
    }

    # Пройти по всем столбцам
    for col in range(2, ws.max_column + 1):
        col_letter = get_column_letter(col)
        cell_ref = f"{col_letter}{row}"

        # Формула
        cell_formula = ws.cell(row=row, column=col)
        if cell_formula.value and isinstance(cell_formula.value, str) and cell_formula.value.startswith('='):
            row_data["formulas"][col_letter] = cell_formula.value

        # Значение
        cell_value = ws_values.cell(row=row, column=col)
        if cell_value.value is not None:
            if isinstance(cell_value.value, (int, float)):
                row_data["values"][col_letter] = float(cell_value.value)
            else:
                row_data["values"][col_letter] = str(cell_value.value)

    # Итого (последний столбец)
    last_col = ws.max_column
    total_cell = ws_values.cell(row=row, column=last_col)
    if isinstance(total_cell.value, (int, float)):
        row_data["total"] = float(total_cell.value)

    if row_data["values"] or row_data["formulas"]:
        all_parameters[label_str] = row_data

print(f"\nНайдено строк с данными: {len(all_parameters)}")

# Вывод ВСЕХ параметров
print("\n" + "=" * 100)
print("СПИСОК ВСЕХ ПАРАМЕТРОВ")
print("=" * 100)

for i, (label, data) in enumerate(all_parameters.items(), 1):
    print(f"\n{i}. {label}")
    print(f"   Row: {data['row']}")

    if data['values']:
        print(f"   Значений: {len(data['values'])}")
        # Показать первые 3 значения
        vals_sample = list(data['values'].items())[:3]
        for col, val in vals_sample:
            if isinstance(val, float):
                val_str = f"{val:,.2f}" if abs(val) < 1000 else f"{val:,.0f}"
            else:
                val_str = str(val)[:50]
            print(f"     {col}: {val_str}")

    if data['formulas']:
        print(f"   Формул: {len(data['formulas'])}")
        # Показать первую формулу
        first_formula = list(data['formulas'].items())[0]
        print(f"     {first_formula[0]}: {first_formula[1][:60]}")

    if data['total'] is not None:
        total_str = f"{data['total']:,.2f}" if abs(data['total']) < 1000 else f"{data['total']:,.0f}"
        print(f"   Итого: {total_str}")

# Поиск ключевых параметров
print("\n" + "=" * 100)
print("КЛЮЧЕВЫЕ ПАРАМЕТРЫ ФИНМОДЕЛИ")
print("=" * 100)

keywords = {
    "расходы": "CAPEX",
    "доходы": "Revenue",
    "прибыль": "Profit",
    "налог": "Tax",
    "операц": "OPEX",
    "cash": "Cash Flow",
    "npv": "NPV",
    "доходность": "IRR",
    "ставка": "Discount Rate"
}

key_params = {}
for keyword, category in keywords.items():
    matching = {label: data for label, data in all_parameters.items()
                if keyword.lower() in label.lower()}
    if matching:
        key_params[category] = matching

print("\nНайденные категории:")
for category, params in key_params.items():
    print(f"\n{category}:")
    for label, data in params.items():
        total_str = f"{data['total']:,.0f}" if data['total'] else "N/A"
        print(f"  - {label} (Row {data['row']}): ИТОГО = {total_str}")

# Сохранение в JSON
output_data = {
    "file": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "total_parameters": len(all_parameters),
    "parameters": all_parameters,
    "key_categories": {
        category: {label: data["row"] for label, data in params.items()}
        for category, params in key_params.items()
    }
}

output_path = os.path.join(os.path.dirname(__file__), "data", "all_parameters.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False, default=str)

print(f"\n\nВсе параметры сохранены: {output_path}")

# Сохранение в текстовый файл
report_lines = []
report_lines.append("=" * 100)
report_lines.append("ФИНМОДЕЛЬ JOIS - ВСЕ ПАРАМЕТРЫ")
report_lines.append("=" * 100)
report_lines.append(f"\nВсего параметров: {len(all_parameters)}")
report_lines.append("")

for i, (label, data) in enumerate(all_parameters.items(), 1):
    report_lines.append("")
    report_lines.append(f"{i}. {label} (Row {data['row']})")

    if data['values']:
        report_lines.append(f"   Значений: {len(data['values'])}")
        for col, val in data['values'].items():
            if isinstance(val, float):
                val_str = f"{val:,.2f}"
            else:
                val_str = str(val)[:50]
            report_lines.append(f"     {col}: {val_str}")

    if data['formulas']:
        report_lines.append(f"   Формулы:")
        for col, formula in data['formulas'].items():
            report_lines.append(f"     {col}: {formula}")

    if data['total'] is not None:
        report_lines.append(f"   ИТОГО: {data['total']:,.2f}")

report_path = os.path.join(os.path.dirname(__file__), "data", "all_parameters_report.txt")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print(f"Отчет сохранен: {report_path}")

print("\n" + "=" * 100)
print("ГОТОВО!")
print("=" * 100)
print(f"\nВсего найдено параметров: {len(all_parameters)}")
print(f"Ключевых категорий: {len(key_params)}")

