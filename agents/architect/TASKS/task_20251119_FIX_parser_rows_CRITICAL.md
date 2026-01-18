# КРИТИЧНАЯ ЗАДАЧА: Исправить строки в парсере финмодели

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🔴 КРИТИЧНЫЙ
**Статус:** К ВЫПОЛНЕНИЮ
**Время:** 1-2 часа

---

## Проблема

Парсер `parse_fm.py` использует **НЕПРАВИЛЬНЫЕ строки** для извлечения данных:

```python
# НЕПРАВИЛЬНО:
revenue_by_period = extract_row_values(ws, 100, 2, periods + 1)  # Row 100 - ???
capex_by_period = extract_row_values(ws, 150, 2, periods + 1)    # Row 150 - ???
```

**KPI извлекаются ПРАВИЛЬНО:**
- Row 379: net_profit = 5,871 млрд ₽ ✓
- Row 380: irr = 2.57% ✓
- Row 383: npv = 2,746 млрд ₽ ✓
- Row 399: llcr = 1.20 ✓

---

## Задача

Найти **ПРАВИЛЬНЫЕ строки** в листе "ФМ" для ВСЕХ параметров и исправить парсер.

---

## Шаги

### Шаг 1: Анализ файла — найти правильные строки

**Файл:** `disser/backend/find_correct_rows.py` ← **СОЗДАТЬ**

```python
"""Поиск правильных строк в листе ФМ"""
import openpyxl
import os

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"

wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb["ФМ"]

print("=" * 100)
print("ПОИСК ПРАВИЛЬНЫХ СТРОК")
print("=" * 100)

keywords = {
    "Доходы": ["Revenue", "Выручка", "Доходы от продаж"],
    "CAPEX": ["CAPEX", "Расходы на строительство", "Капитальные затраты"],
    "OPEX": ["OPEX", "Операционные расходы"],
    "Налог": ["Налог", "Tax"],
    "Кредит": ["Кредит", "Loan", "Займ"],
    "Проценты": ["Проценты", "Interest"],
    "Погашение": ["Погашение", "Repayment"],
    "FCF": ["Free Cash Flow", "FCF", "Свободный денежный"],
    "OCF": ["Operating Cash Flow", "OCF", "Операционный"],
    "ICF": ["Investing Cash Flow", "ICF", "Инвестиционный"],
}

found_rows = {}

for category, search_terms in keywords.items():
    for row in range(1, ws.max_row + 1):
        cell_a = ws.cell(row=row, column=1)
        if cell_a.value and isinstance(cell_a.value, str):
            label = cell_a.value.lower()

            for term in search_terms:
                if term.lower() in label:
                    # Проверить есть ли данные в этой строке
                    has_data = False
                    for col in range(2, ws.max_column + 1):
                        val = ws.cell(row=row, column=col).value
                        if isinstance(val, (int, float)) and abs(val) > 100:
                            has_data = True
                            break

                    if has_data:
                        if category not in found_rows:
                            found_rows[category] = []

                        # Получить значения из первых 5 колонок
                        values = []
                        for col in range(2, min(7, ws.max_column + 1)):
                            val = ws.cell(row=row, column=col).value
                            if isinstance(val, (int, float)):
                                values.append(f"{val:,.0f}")
                            else:
                                values.append(str(val)[:20])

                        found_rows[category].append({
                            "row": row,
                            "label": cell_a.value[:80],
                            "values": values
                        })
                        break

# Вывод результатов
for category, rows in found_rows.items():
    print(f"\n{category}:")
    for r in rows:
        print(f"  Row {r['row']}: {r['label']}")
        print(f"    Первые значения: {' | '.join(r['values'][:3])}")

print("\n" + "=" * 100)
print("ПРОВЕРКА ЭТАЛОННЫХ ЗНАЧЕНИЙ (Row 379-399)")
print("=" * 100)

for row in [373, 379, 380, 381, 382, 383, 384, 386, 387, 388, 389, 390, 399]:
    label = ws.cell(row=row, column=1).value
    val = ws.cell(row=row, column=2).value

    if label and val:
        if isinstance(val, (int, float)):
            val_str = f"{val:,.2f}" if abs(val) < 1000 else f"{val:,.0f}"
        else:
            val_str = str(val)

        print(f"Row {row}: {str(label)[:60]} = {val_str}")

wb.close()
```

**Запустить:**
```bash
cd disser/backend
python find_correct_rows.py
```

**Ожидаемый вывод:**
- Row XXX: Доходы от продаж
- Row YYY: Расходы на строительство (CAPEX)
- Row 379: Чистая прибыль = 5,871,157,253
- Row 383: NPV = 2,745,916,544
- Row 399: LLCR = 1.20

---

### Шаг 2: Исправить parse_fm.py

**Файл:** `disser/backend/parsers/parse_fm.py`

**Заменить строки** (после нахождения правильных номеров):

```python
# БЫЛО:
revenue_by_period = extract_row_values(ws, 100, 2, periods + 1)
capex_by_period = extract_row_values(ws, 150, 2, periods + 1)

# СТАЛО (пример, нужно найти правильные номера):
revenue_by_period = extract_row_values(ws, XXX, 2, periods + 1)  # Доходы от продаж
capex_by_period = extract_row_values(ws, YYY, 2, periods + 1)    # CAPEX
```

Также проверить ВСЕ другие строки:
- Financing (Row 210-280) — правильные ли?
- Taxes (Row 290-330) — правильные ли?
- Cash Flow (Row 340-370) — правильные ли?

---

### Шаг 3: Проверка

**Создать тест:**

```python
from backend.parsers.parse_fm import parse_fm

fm = parse_fm()

# Проверить KPI
assert abs(fm['kpi']['npv'] - 2745916544) < 1000, f"NPV wrong: {fm['kpi']['npv']}"
assert abs(fm['kpi']['irr'] - 0.0257) < 0.001, f"IRR wrong: {fm['kpi']['irr']}"
assert abs(fm['kpi']['net_profit'] - 5871157253) < 1000, f"Net profit wrong: {fm['kpi']['net_profit']}"
assert abs(fm['kpi']['llcr'] - 1.20) < 0.01, f"LLCR wrong: {fm['kpi']['llcr']}"

print("✓ KPI values correct!")
print(f"  NPV: {fm['kpi']['npv']/1e9:.2f} млрд ₽")
print(f"  IRR: {fm['kpi']['irr']*100:.2f}%")
print(f"  Net Profit: {fm['kpi']['net_profit']/1e9:.2f} млрд ₽")
print(f"  LLCR: {fm['kpi']['llcr']:.2f}")

# Проверить что Revenue > 0
assert fm['revenue']['total'] > 0, "Revenue должен быть > 0"

# Проверить что CAPEX < 0 (расходы)
assert fm['capex']['total'] < 0, "CAPEX должен быть < 0 (расходы)"

print("✓ All checks passed!")
```

---

### Шаг 4: Документация

**Добавить в `parse_fm.py`:**

```python
"""
Parser for 'ФМ' (Financial Model) sheet from Финмодель JOIS.xlsx

Структура файла:
- Row 4-11: Timeline (даты, кварталы)
- Row 13-70: ТЭП (площади)
- Row XXX: Revenue (Доходы от продаж)
- Row YYY: CAPEX (Расходы на строительство)
- Row 373: Себестоимость
- Row 379: Чистая прибыль = 5,871 млрд ₽
- Row 380: IRR = 2.57%
- Row 382: Cash out
- Row 383: NPV = 2,746 млрд ₽
- Row 399: LLCR = 1.20

Всего: 399 строк, 97 столбцов (периодов)
"""
```

---

## Критерии приемки

- [ ] Найдены правильные строки для Revenue
- [ ] Найдены правильные строки для CAPEX
- [ ] Найдены правильные строки для Financing
- [ ] Найдены правильные строки для Taxes
- [ ] Найдены правильные строки для Cash Flow
- [ ] `parse_fm.py` исправлен
- [ ] KPI извлекаются правильно (NPV = 2.746 млрд, IRR = 2.57%, LLCR = 1.20)
- [ ] Тесты pass
- [ ] Linting чистый

---

## Файлы для изменения

1. `disser/backend/find_correct_rows.py` ← **СОЗДАТЬ** (для поиска)
2. `disser/backend/parsers/parse_fm.py` ← **ИСПРАВИТЬ** (заменить номера строк)
3. `disser/backend/tests/test_financial_model_loader.py` ← **ОБНОВИТЬ** (проверить значения)

---

## Время выполнения

- Шаг 1: Поиск строк — 30 мин
- Шаг 2: Исправление парсера — 30 мин
- Шаг 3: Тестирование — 20 мин
- Шаг 4: Документация — 10 мин

**Итого: 1.5 часа**

---

**ВАЖНО:** Парсер должен извлекать данные из **ПРАВИЛЬНЫХ** строк, как на скриншоте пользователя!

