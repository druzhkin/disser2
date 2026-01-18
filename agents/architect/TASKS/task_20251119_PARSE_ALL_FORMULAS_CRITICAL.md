# КРИТИЧНАЯ ЗАДАЧА: Парсинг ВСЕХ формул финмодели

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🔴 КРИТИЧНЫЙ
**Время:** 20-30 часов
**Сложность:** ⭐⭐⭐⭐⭐ ОЧЕНЬ ВЫСОКАЯ

---

## ЦЕЛЬ

Извлечь **ВСЕ формулы** из Excel файла и воссоздать полную финансовую модель в Python с пониманием всех зависимостей.

---

## ОБНАРУЖЕННЫЕ ФОРМУЛЫ

### Column G (итоговые значения):

```excel
Row 379 (Net Profit):  =SUM(L379:CS379)
Row 380 (IRR):         =(1+IRR(L379:CS379,1%))^4-1
Row 383 (NPV):         =NPV(((1+G384)^(1/4)-1),L379:CS379)
Row 399 (LLCR):        =(G379+G320 - G302)/(+G320 - G302)
Row 228 (Revenue):     =SUM(L228:CS228)
Row 180 (CAPEX):       =SUM(L180:CS180)
```

### Периодические данные (по периодам L, M, N, ...):

```excel
Net Profit период L:  =L368+L370+L371+L372
Revenue период L:     =L243+L253
```

---

## ЭТАПЫ РАБОТЫ

### Этап 1: Полное сканирование структуры (3-4 часа)

**Файл:** `disser/backend/parsers/excel_structure_analyzer.py`

**Задачи:**
1. Извлечь ВСЕ формулы из листа ФМ (1505 строк!)
2. Построить граф зависимостей (какая строка от каких зависит)
3. Найти все "входные" параметры (ячейки без формул)
4. Найти все "выходные" KPI (итоговые формулы)
5. Идентифицировать группы расчетов (Revenue, CAPEX, OPEX, Tax, etc.)

**Output:** JSON с полной структурой
```json
{
  "rows": {
    "379": {
      "label": "Net Profit",
      "formula_g": "=SUM(L379:CS379)",
      "formula_l": "=L368+L370+L371+L372",
      "depends_on": [368, 370, 371, 372],
      "type": "output"
    }
  },
  "dependencies": {
    "379": [368, 370, 371, 372],
    "368": [...]
  }
}
```

---

### Этап 2: Парсинг формул (4-5 часов)

**Файл:** `disser/backend/parsers/formula_parser.py`

**Задачи:**
1. Создать парсер Excel формул → Python функции
2. Распознать функции: SUM, IRR, NPV, IF, AND, OR, MAX, MIN
3. Распознать ссылки: L379, G384, L379:CS379
4. Распознать операторы: +, -, *, /, ^
5. Преобразовать в Python AST

**Пример:**
```python
# Excel: =SUM(L379:CS379)
# Python:
def sum_l379_cs379(data, period_range):
    return sum(data['row_379'][col] for col in period_range)

# Excel: =(1+IRR(L379:CS379,1%))^4-1
# Python:
def irr_annual(cashflows):
    irr_quarterly = numpy_financial.irr(cashflows)
    return (1 + irr_quarterly) ** 4 - 1
```

---

### Этап 3: Идентификация блоков (3-4 часа)

**Файл:** `disser/backend/parsers/block_identifier.py`

**Задачи:**
1. Группировать строки по блокам:
   - Revenue (строки 220-230?)
   - CAPEX (строки 170-190?)
   - OPEX (строки ???)
   - Tax (строки ???)
   - Financing (строки ???)
   - Net Profit (строки ???)
2. Найти связи между блоками
3. Определить порядок расчета

**Output:** Граф вычислений
```
Inputs → Revenue → Gross Profit → Tax → EBIT → Interest → Net Profit → IRR/NPV
       → CAPEX   →
       → OPEX    →
```

---

### Этап 4: Воссоздание модели (5-6 часов)

**Файл:** `disser/backend/models/reconstructed_financial_model.py`

**Задачи:**
1. Создать класс `ReconstructedFinancialModel`
2. Реализовать ВСЕ формулы из Excel
3. Сохранить зависимости
4. Реализовать пересчет при изменении входных данных

**Структура:**
```python
class ReconstructedFinancialModel:
    def __init__(self, inputs: Dict):
        self.inputs = inputs
        self.periods = 86
        self.results = {}

    def calculate_revenue(self, period: int) -> float:
        """Row 228, period = L243 + L253"""
        return self.get_cell(243, period) + self.get_cell(253, period)

    def calculate_capex(self, period: int) -> float:
        """Row 180"""
        return self.get_cell(..., period)

    def calculate_net_profit(self, period: int) -> float:
        """Row 379 = L368 + L370 + L371 + L372"""
        return (
            self.get_cell(368, period) +
            self.get_cell(370, period) +
            self.get_cell(371, period) +
            self.get_cell(372, period)
        )

    def calculate_irr(self) -> float:
        """Row 380: (1+IRR(L379:CS379,1%))^4-1"""
        cashflows = [self.calculate_net_profit(p) for p in range(self.periods)]
        irr_q = np.irr(cashflows)
        return (1 + irr_q) ** 4 - 1

    def calculate_npv(self, discount_rate: float) -> float:
        """Row 383: NPV(((1+G384)^(1/4)-1),L379:CS379)"""
        cashflows = [self.calculate_net_profit(p) for p in range(self.periods)]
        r_q = (1 + discount_rate) ** (1/4) - 1
        return np.npv(r_q, cashflows)

    def get_cell(self, row: int, col: int) -> float:
        """Получить значение ячейки (вычислить или взять из кеша)"""
        if (row, col) in self.results:
            return self.results[(row, col)]

        # Вычислить по формуле
        value = self._calculate_cell(row, col)
        self.results[(row, col)] = value
        return value
```

---

### Этап 5: Mapping входных параметров (2-3 часа)

**Файл:** `disser/backend/parsers/input_mapper.py`

**Задачи:**
1. Найти ВСЕ входные параметры (ячейки без формул)
2. Идентифицировать что они означают
3. Создать mapping: пользовательский ввод → Excel ячейки

**Пример:**
```python
INPUT_MAPPING = {
    "site_area_ga": ("Row 14, Col D", "Площадь участка (га)"),
    "price_residential": ("Row 25, Col D", "Цена жилой недвижимости"),
    "price_commercial": ("Row 26, Col D", "Цена коммерческой"),
    "construction_cost": ("Row 40, Col D", "Стоимость строительства"),
    "discount_rate": ("Row 384, Col G", "Ставка дисконтирования"),
    # ... еще 50+ параметров
}
```

---

### Этап 6: Интеграция с текущей системой (3-4 часа)

**Файл:** `disser/backend/api/routes_reconstructed_fm.py`

**Задачи:**
1. Создать API endpoint `/api/financial-model/calculate`
2. Принимать входные параметры
3. Запускать пересчет модели
4. Возвращать результаты

**Пример запроса:**
```json
POST /api/financial-model/calculate
{
  "site_area_ga": 8.36,
  "price_residential": 150000,
  "construction_cost": 50000,
  "discount_rate": 0.12
}
```

**Ответ:**
```json
{
  "kpi": {
    "npv": 2746000000,
    "irr": 0.0257,
    "net_profit": 5871000000,
    "llcr": 1.20
  },
  "periods": 86,
  "revenue_by_period": [...],
  "capex_by_period": [...],
  "calculations": {
    "row_228": {"formula": "=L243+L253", "value": 38245000000},
    "row_379": {"formula": "=L368+L370+L371+L372", "value": 5871000000}
  }
}
```

---

### Этап 7: Тестирование (2-3 часа)

**Файл:** `disser/backend/tests/test_reconstructed_fm.py`

**Задачи:**
1. Сравнить результаты с Excel
2. Проверить каждую формулу
3. Проверить пересчет при изменении входных данных

**Тесты:**
```python
def test_revenue_calculation():
    model = ReconstructedFinancialModel(inputs)
    revenue = model.calculate_revenue(period=0)
    assert abs(revenue - EXPECTED_REVENUE) < 1000

def test_irr_calculation():
    model = ReconstructedFinancialModel(inputs)
    irr = model.calculate_irr()
    assert abs(irr - 0.0257) < 0.0001

def test_recalculation_on_input_change():
    model = ReconstructedFinancialModel(inputs)
    npv1 = model.calculate_npv(0.12)

    inputs['price_residential'] *= 1.1  # +10%
    model = ReconstructedFinancialModel(inputs)
    npv2 = model.calculate_npv(0.12)

    assert npv2 > npv1  # NPV должен вырасти
```

---

## СТРУКТУРА ФАЙЛОВ

```
disser/backend/
├── parsers/
│   ├── excel_structure_analyzer.py    ← Этап 1 (3-4ч)
│   ├── formula_parser.py              ← Этап 2 (4-5ч)
│   ├── block_identifier.py            ← Этап 3 (3-4ч)
│   └── input_mapper.py                ← Этап 5 (2-3ч)
├── models/
│   └── reconstructed_financial_model.py ← Этап 4 (5-6ч)
├── api/
│   └── routes_reconstructed_fm.py     ← Этап 6 (3-4ч)
└── tests/
    └── test_reconstructed_fm.py       ← Этап 7 (2-3ч)
```

---

## ИНСТРУМЕНТЫ

### Для парсинга формул:
```bash
pip install openpyxl          # Чтение Excel с формулами
pip install numpy-financial   # IRR, NPV
pip install networkx          # Граф зависимостей
pip install ply               # Парсер формул (Lex/Yacc)
```

### Для визуализации:
```bash
pip install graphviz          # Визуализация графа зависимостей
```

---

## РИСКИ И СЛОЖНОСТИ

### Высокая сложность:
1. **1505 строк** в Excel → огромный объем формул
2. Формулы могут быть **вложенными** (формула ссылается на формулу)
3. Могут быть **циклические зависимости**
4. Excel функции ≠ Python (IRR, NPV работают по-разному)
5. Нужно понять **смысл каждой строки** (что она считает)

### Неочевидные проблемы:
1. Скрытые строки/столбцы
2. Условные формулы (IF, SWITCH)
3. Массивы формул
4. Макросы (VBA код)
5. Именованные диапазоны

---

## КРИТЕРИИ ПРИЕМКИ

- [ ] Извлечены ВСЕ формулы из Excel
- [ ] Построен граф зависимостей
- [ ] Идентифицированы все входные параметры
- [ ] Воссоздана модель в Python
- [ ] Результаты совпадают с Excel (NPV, IRR, Net Profit)
- [ ] Модель пересчитывается при изменении входных данных
- [ ] API endpoint работает
- [ ] Все тесты pass
- [ ] Документация полная

---

## ВРЕМЯ ВЫПОЛНЕНИЯ

| Этап | Часы |
|------|------|
| 1. Сканирование структуры | 3-4 |
| 2. Парсинг формул | 4-5 |
| 3. Идентификация блоков | 3-4 |
| 4. Воссоздание модели | 5-6 |
| 5. Mapping входных параметров | 2-3 |
| 6. Интеграция с API | 3-4 |
| 7. Тестирование | 2-3 |
| **ИТОГО** | **22-29 часов** |

---

## АЛЬТЕРНАТИВА (быстрее, но менее точно)

Вместо парсинга ВСЕХ формул, можно:
1. Извлечь только **ключевые формулы** (IRR, NPV, LLCR)
2. Остальное взять из текущей финмодели (`backend/modules/finance/`)
3. Время: 5-7 часов

**Но это не будет полным воссозданием модели.**

---

## РЕКОМЕНДАЦИЯ АРХИТЕКТОРА

⚠️ **Задача очень сложная и трудоемкая** (22-29 часов)

**Вопросы:**
1. Это действительно нужно для диссертации?
2. Достаточно ли текущей финмодели + эталонных данных?
3. Есть ли время на 20-30 часов работы?

**Если да** → начинаем с Этапа 1 (сканирование структуры)
**Если нет** → используем текущий парсер + собственную финмодель

---

**Продолжаем с полным парсингом?**

