"""Анализ РЕАЛЬНОЙ финмодели напрямую из корня"""
import pandas as pd
import os
import json

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\Финмодель JOIS.xlsx"

print("=" * 100)
print("АНАЛИЗ РЕАЛЬНОЙ ФИНМОДЕЛИ (399 строк, 7298 формул)")
print("=" * 100)

# Загрузка
df = pd.read_excel(file_path, sheet_name="ФМ", header=None)
print(f"\nРазмер: {df.shape[0]} rows x {df.shape[1]} columns")

# Ключевые показатели (строки 370-399)
print("\n" + "=" * 100)
print("ФИНАНСОВЫЕ ПОКАЗАТЕЛИ (Строки 370-399)")
print("=" * 100)

key_rows = {}

for idx in range(370, min(400, len(df))):
    row = df.iloc[idx]

    # Первая колонка - название
    label = row[0] if pd.notna(row[0]) else None

    if label and isinstance(label, str):
        # Собрать все числовые значения
        values = []
        for col_idx, v in enumerate(row[1:], start=1):
            if pd.notna(v) and isinstance(v, (int, float)):
                values.append({
                    "col": col_idx,
                    "value": float(v)
                })

        if values or label:  # Сохранить даже если нет значений
            key_rows[idx + 1] = {
                "row": idx + 1,
                "label": label,
                "values": values
            }

            # Вывод
            print(f"\nRow {idx+1}: {label}")
            if values:
                # Показать первое и последнее значение
                first = values[0]["value"]
                last = values[-1]["value"] if len(values) > 1 else first

                if abs(first) > 1000:
                    print(f"  Первое: {first:,.0f}")
                else:
                    print(f"  Первое: {first:.2f}")

                if len(values) > 1:
                    if abs(last) > 1000:
                        print(f"  Последнее: {last:,.0f}")
                    else:
                        print(f"  Последнее: {last:.2f}")

                print(f"  Всего значений: {len(values)}")

# Поиск конкретных показателей
print("\n" + "=" * 100)
print("КЛЮЧЕВЫЕ ПОКАЗАТЕЛИ")
print("=" * 100)

found = {}

search_terms = {
    "NPV": "NPV",
    "IRR": ["IRR", "Доходность"],
    "LLCR": "LLCR",
    "Cash out": "Cash",
    "Чистая прибыль": "Чистая прибыль",
    "Себестоимость": "Себестоимость"
}

for category, terms in search_terms.items():
    if isinstance(terms, str):
        terms = [terms]

    for row_num, data in key_rows.items():
        label = data["label"]
        for term in terms:
            if term.lower() in label.lower():
                found[category] = data
                print(f"\n{category}:")
                print(f"  Row {row_num}: {label}")
                if data["values"]:
                    val = data["values"][0]["value"]
                    if abs(val) > 1000:
                        print(f"  Значение: {val:,.0f}")
                    else:
                        print(f"  Значение: {val:.4f}")
                break

# Timeline (строки 4-11)
print("\n" + "=" * 100)
print("TIMELINE (Строки 4-11)")
print("=" * 100)

timeline = {}

for idx in range(4, 12):
    row = df.iloc[idx - 1]  # pandas 0-based
    label = row[0] if pd.notna(row[0]) else f"Row {idx}"

    # Собрать значения
    values = []
    for col_idx, v in enumerate(row[1:30], start=1):  # Первые 30 колонок
        if pd.notna(v):
            values.append(str(v)[:50])

    if values:
        timeline[f"Row {idx}"] = {
            "label": str(label)[:80],
            "values": values[:10]  # Первые 10
        }

        print(f"\nRow {idx}: {label}")
        print(f"  Первые значения: {values[:5]}")

# Техн-эк параметры (строки 13-70)
print("\n" + "=" * 100)
print("ТЕХНИКО-ЭКОНОМИЧЕСКИЕ ПАРАМЕТРЫ (Строки 13-30)")
print("=" * 100)

tep_params = {}

for idx in range(13, 31):
    row = df.iloc[idx - 1]
    label = row[0] if pd.notna(row[0]) else None

    if label and isinstance(label, str):
        # Первое числовое значение
        first_val = None
        for v in row[1:]:
            if pd.notna(v) and isinstance(v, (int, float)):
                first_val = v
                break

        tep_params[idx] = {
            "row": idx,
            "label": label[:80],
            "value": first_val
        }

        print(f"\nRow {idx}: {label}")
        if first_val is not None:
            if abs(first_val) > 100:
                print(f"  Значение: {first_val:,.0f}")
            else:
                print(f"  Значение: {first_val:.2f}")

# Сохранение
output = {
    "file": "Финмодель JOIS.xlsx (FULL)",
    "sheet": "ФМ",
    "size": f"{df.shape[0]} x {df.shape[1]}",
    "key_indicators": {
        k: {
            "row": v["row"],
            "label": v["label"],
            "value": v["values"][0]["value"] if v["values"] else None
        } for k, v in found.items()
    },
    "timeline": timeline,
    "tep_params": {
        f"Row {k}": {
            "label": v["label"],
            "value": v["value"]
        } for k, v in list(tep_params.items())[:10]  # Первые 10
    }
}

output_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\finmodel_FULL_extracted.json"
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False, default=str)

print(f"\n\n" + "=" * 100)
print("ИТОГО")
print("=" * 100)
print(f"Финансовых показателей: {len(found)}")
print(f"Timeline параметров: {len(timeline)}")
print(f"ТЭП параметров: {len(tep_params)}")
print(f"\nДанные сохранены: {output_path}")

