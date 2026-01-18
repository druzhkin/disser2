# КРИТИЧНАЯ ЗАДАЧА: ПРАВИЛЬНЫЙ парсинг финмодели (ПЕРЕДЕЛАТЬ)

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🔴 КРИТИЧНЫЙ
**Статус:** К ВЫПОЛНЕНИЮ
**Время:** 2-3 часа

---

## КОНТЕКСТ

Экзекутор "исправил" парсер, но использовал **СТАРЫЕ НЕПРАВИЛЬНЫЕ ДАННЫЕ** из `etalon_financial_model.json`:
- Revenue: 12.4 млн ₽ ← **НЕПРАВИЛЬНО!**
- CAPEX: -5.7 млн ₽ ← **НЕПРАВИЛЬНО!**
- Периоды: 10 ← **НЕПРАВИЛЬНО!**

**Правильные данные** (из Excel скриншота пользователя):
- **Чистая прибыль**: 5,871 млрд ₽
- **NPV**: 2,746 млрд ₽
- **IRR**: 2.57%
- **LLCR**: 1.20
- **Периоды**: 97

---

## ЗАДАЧА

Найти **ПРАВИЛЬНЫЕ** строки в Excel файле и извлечь **ВСЕ 97 периодов**.

---

## Шаг 1: Автоматический поиск строк с большими числами

**Файл:** `disser/backend/find_large_numbers_rows.py` ← **СОЗДАТЬ**

```python
"""Поиск строк с большими числами (миллиарды)"""
import openpyxl
import os

file_path = os.path.join(
    os.path.dirname(__file__),
    "data",
    "Финмодель JOIS.xlsx"
)

wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb["ФМ"]

print("=" * 100)
print("ПОИСК СТРОК С БОЛЬШИМИ ЧИСЛАМИ")
print("=" * 100)

print(f"\nРазмер листа: {ws.max_row} rows x {ws.max_column} columns")

# Найти строки где сумма значений > 100 млн
large_rows = []

for row in range(1, ws.max_row + 1):
    label = ws.cell(row=row, column=1).value

    if not label:
        continue

    # Суммировать все числовые значения в строке
    row_sum = 0
    row_values = []

    for col in range(2, ws.max_column + 1):
        val = ws.cell(row=row, column=col).value
        if isinstance(val, (int, float)):
            row_sum += abs(val)
            if abs(val) > 1000:  # Значимые числа
                row_values.append(val)

    # Если сумма > 100 млн - это важная строка
    if row_sum > 100_000_000:
        large_rows.append({
            "row": row,
            "label": str(label)[:80],
            "sum": row_sum,
            "count": len(row_values),
            "first_values": row_values[:5]
        })

# Сортировка по сумме
large_rows.sort(key=lambda x: x["sum"], reverse=True)

print(f"\nНайдено строк с большими числами: {len(large_rows)}")
print("\nТоп-20 строк:")

for item in large_rows[:20]:
    print(f"\nRow {item['row']}: {item['label']}")
    print(f"  Сумма: {item['sum']:,.0f} руб = {item['sum']/1e9:.2f} млрд")
    print(f"  Значений: {item['count']}")

    # Показать первые 3 значения
    if item['first_values']:
        vals_str = ", ".join([f"{v:,.0f}" for v in item['first_values'][:3]])
        print(f"  Первые: {vals_str}")

# Проверить эталонные строки KPI
print("\n" + "=" * 100)
print("ПРОВЕРКА ЭТАЛОННЫХ KPI (Row 373-399)")
print("=" * 100)

kpi_rows = [373, 379, 380, 381, 382, 383, 384, 386, 387, 388, 389, 390, 399]

for row in kpi_rows:
    label = ws.cell(row=row, column=1).value
    val = ws.cell(row=row, column=2).value

    if label:
        if isinstance(val, (int, float)):
            if abs(val) > 1000:
                val_str = f"{val:,.0f} = {val/1e9:.2f} млрд"
            else:
                val_str = f"{val:.4f}"
        else:
            val_str = str(val)

        print(f"Row {row}: {str(label)[:60]} = {val_str}")

wb.close()

print("\n" + "=" * 100)
print("ГОТОВО")
print("=" * 100)
```

**Запустить:**
```bash
cd disser/backend
python find_large_numbers_rows.py
```

**Ожидаемый вывод:**
```
Row XXX: Доходы от продаж | SUM = 38+ млрд
Row YYY: Расходы на строительство | SUM = 29+ млрд
Row 379: Чистая прибыль = 5,871,157,253 = 5.87 млрд
Row 383: NPV = 2,745,916,544 = 2.75 млрд
Row 399: LLCR = 1.2014
```

---

## Шаг 2: Исправить parse_fm.py с ПРАВИЛЬНЫМИ строками

**Файл:** `disser/backend/parsers/parse_fm.py`

**УДАЛИТЬ:**
```python
# УДАЛИТЬ использование etalon_financial_model.json!
from backend.core.etalon_loader import load_etalon_data
etalon = load_etalon_data()
```

**ЗАМЕНИТЬ на прямой парсинг Excel:**

```python
def parse_fm() -> Dict[str, Any]:
    """Parse ФМ sheet from financial model (399 rows, 97 periods)."""
    file_path = get_excel_file_path()

    wb = openpyxl.load_workbook(file_path, data_only=True)
    ws = wb["ФМ"]

    log.info("Parsing ФМ sheet: %d rows x %d columns", ws.max_row, ws.max_column)

    # Определить количество периодов (колонки B onwards)
    periods = ws.max_column - 1  # 97 периодов

    # KPI (ПРАВИЛЬНЫЕ строки, проверены):
    net_profit = ws.cell(row=379, column=2).value  # 5.871 млрд
    irr = ws.cell(row=380, column=2).value         # 2.57%
    npv = ws.cell(row=383, column=2).value         # 2.746 млрд
    llcr = ws.cell(row=399, column=2).value        # 1.20

    # Revenue - найти правильную строку (из Шага 1)
    # TODO: Заменить XXX на правильный номер строки из find_large_numbers_rows.py
    revenue_by_period = extract_row_values(ws, XXX, 2, periods + 1)

    # CAPEX - найти правильную строку (из Шага 1)
    # TODO: Заменить YYY на правильный номер строки
    capex_by_period = extract_row_values(ws, YYY, 2, periods + 1)

    # Проверка: сумма должна быть в миллиардах!
    revenue_total = sum(revenue_by_period)
    capex_total = sum(capex_by_period)

    assert revenue_total > 1_000_000_000, f"Revenue слишком мал: {revenue_total}"
    assert capex_total < -1_000_000_000, f"CAPEX слишком мал: {capex_total}"

    log.info("Revenue total: %.2f млрд", revenue_total / 1e9)
    log.info("CAPEX total: %.2f млрд", capex_total / 1e9)

    return {
        "timeline": {
            "periods": periods,  # 97
            "start_date": "Q1 2024",
            "end_date": f"Q{((periods - 1) % 4) + 1} {2024 + (periods - 1) // 4}",
        },
        "revenue": {
            "by_period": revenue_by_period,
            "total": float(revenue_total),
        },
        "capex": {
            "by_period": capex_by_period,
            "total": float(capex_total),
        },
        "kpi": {
            "net_profit": float(net_profit),
            "irr": float(irr),
            "npv": float(npv),
            "llcr": float(llcr),
        },
    }
```

---

## Шаг 3: Проверка

**Создать тест:**

```python
from backend.parsers.parse_fm import parse_fm

fm = parse_fm()

print("=" * 100)
print("ПРОВЕРКА ПАРСЕРА")
print("=" * 100)

# Проверить периоды
assert fm['timeline']['periods'] == 97, f"Периодов должно быть 97, а не {fm['timeline']['periods']}"
print("✓ Периоды: 97")

# Проверить KPI (из скриншота пользователя)
assert abs(fm['kpi']['npv'] - 2745916544) < 1000, f"NPV неправильный: {fm['kpi']['npv']}"
assert abs(fm['kpi']['irr'] - 0.0257) < 0.001, f"IRR неправильный: {fm['kpi']['irr']}"
assert abs(fm['kpi']['net_profit'] - 5871157253) < 1000, f"Net profit неправильный: {fm['kpi']['net_profit']}"
assert abs(fm['kpi']['llcr'] - 1.20) < 0.01, f"LLCR неправильный: {fm['kpi']['llcr']}"
print("✓ KPI правильные:")
print(f"  NPV: {fm['kpi']['npv']/1e9:.2f} млрд ₽")
print(f"  IRR: {fm['kpi']['irr']*100:.2f}%")
print(f"  Net Profit: {fm['kpi']['net_profit']/1e9:.2f} млрд ₽")
print(f"  LLCR: {fm['kpi']['llcr']:.2f}")

# Проверить Revenue (должен быть > 1 млрд)
assert fm['revenue']['total'] > 1_000_000_000, f"Revenue слишком мал: {fm['revenue']['total']}"
print(f"✓ Revenue: {fm['revenue']['total']/1e9:.2f} млрд ₽")

# Проверить CAPEX (должен быть < -1 млрд)
assert fm['capex']['total'] < -1_000_000_000, f"CAPEX слишком мал: {fm['capex']['total']}"
print(f"✓ CAPEX: {fm['capex']['total']/1e9:.2f} млрд ₽")

print("\n✓ ВСЕ ПРОВЕРКИ ПРОШЛИ!")
```

---

## Критерии приемки

- [ ] Найдены правильные строки для Revenue (сумма > 1 млрд)
- [ ] Найдены правильные строки для CAPEX (сумма < -1 млрд)
- [ ] Парсер извлекает **97 периодов** (не 10!)
- [ ] KPI правильные:
  - [ ] NPV = 2,746 млрд ₽
  - [ ] IRR = 2.57%
  - [ ] Net Profit = 5,871 млрд ₽
  - [ ] LLCR = 1.20
- [ ] Revenue > 1 млрд ₽
- [ ] CAPEX < -1 млрд ₽
- [ ] Тесты pass
- [ ] Linting чистый

---

## Время выполнения

- Шаг 1: Поиск строк — 30 мин
- Шаг 2: Исправление парсера — 1 час
- Шаг 3: Тестирование — 30 мин

**Итого: 2 часа**

---

**ВАЖНО:**
1. **НЕ ИСПОЛЬЗОВАТЬ** `etalon_financial_model.json` — там старые данные!
2. Парсить **ПРЯМО из Excel** файла (399 строк, 97 периодов)
3. Проверить что числа в **миллиардах**, а не миллионах!

