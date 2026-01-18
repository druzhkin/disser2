"""Извлечение ПОЛНОЙ финансовой модели"""
import pandas as pd
from openpyxl import load_workbook
import os
import json

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

print("=" * 100)
print("ИЗВЛЕЧЕНИЕ ПОЛНОЙ ФИНАНСОВОЙ МОДЕЛИ")
print("=" * 100)

# Загрузка
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)
print(f"\nРазмер: {df.shape[0]} rows x {df.shape[1]} columns")

# Ключевые показатели (строки 370-399)
print("\n" + "=" * 100)
print("КЛЮЧЕВЫЕ ПОКАЗАТЕЛИ ФИНМОДЕЛИ")
print("=" * 100)

key_indicators = {}

for idx in range(370, min(400, len(df))):
    row = df.iloc[idx]

    # Первая колонка - название показателя
    label = row[0] if pd.notna(row[0]) else None

    if label and isinstance(label, str):
        # Собрать значения
        values = []
        for v in row[1:]:
            if pd.notna(v) and isinstance(v, (int, float)):
                values.append(float(v))

        if values:
            key_indicators[label] = {
                "row": idx + 1,
                "label": label,
                "values": values,
                "first_value": values[0] if values else None,
                "last_value": values[-1] if values else None
            }

            # Вывод
            print(f"\nRow {idx+1}: {label}")
            if len(values) > 0:
                print(f"  Первое значение: {values[0]:,.2f}")
            if len(values) > 1:
                print(f"  Последнее значение: {values[-1]:,.2f}")
            print(f"  Всего значений: {len(values)}")

# Поиск конкретных показателей
print("\n" + "=" * 100)
print("ПОИСК КЛЮЧЕВЫХ ПОКАЗАТЕЛЕЙ")
print("=" * 100)

keywords = {
    "NPV": ["NPV", "npv"],
    "IRR": ["IRR", "Доходность"],
    "LLCR": ["LLCR", "llcr"],
    "Cash out": ["Cash out", "cash out"],
    "Чистая прибыль": ["Чистая прибыль", "чистая прибыль"]
}

found = {}

for category, search_terms in keywords.items():
    print(f"\n{category}:")
    for label, data in key_indicators.items():
        for term in search_terms:
            if term.lower() in label.lower():
                found[category] = data
                print(f"  ✓ Найдено: Row {data['row']} - {label}")
                if data['first_value']:
                    print(f"    Значение: {data['first_value']:,.2f}")
                break

# Timeline (строки 5-11)
print("\n" + "=" * 100)
print("TIMELINE")
print("=" * 100)

timeline_rows = [5, 6, 7, 8, 9, 10, 11]
timeline = {}

for idx in timeline_rows:
    row = df.iloc[idx - 1]  # pandas 0-based
    label = row[0] if pd.notna(row[0]) else None

    if label:
        values = [v for v in row[1:20] if pd.notna(v)]  # Первые 20 колонок
        if values:
            timeline[label] = values
            print(f"\nRow {idx}: {label}")
            print(f"  Значения: {values[:5]}")  # Первые 5

# Сохранение
output = {
    "file": "Финмодель JOIS.xlsx",
    "sheet": "ФМ",
    "size": f"{df.shape[0]} x {df.shape[1]}",
    "key_indicators": {k: {
        "row": v["row"],
        "label": v["label"],
        "value": v["first_value"]
    } for k, v in found.items()},
    "timeline": timeline
}

output_path = os.path.join(os.path.dirname(__file__), "data", "finmodel_extracted.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False, default=str)

print(f"\n\nДанные сохранены: {output_path}")

print("\n" + "=" * 100)
print("ИТОГО")
print("=" * 100)
print(f"Ключевых показателей извлечено: {len(found)}")
print(f"Timeline параметров: {len(timeline)}")

