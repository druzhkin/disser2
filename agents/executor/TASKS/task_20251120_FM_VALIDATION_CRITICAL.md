# ЗАДАЧА: Валидация воссозданной финмодели

**Дата:** 2025-11-20
**Приоритет:** КРИТИЧЕСКИЙ
**Время:** 2-3 часа
**Статус:** НОВАЯ

---

## КОНТЕКСТ

Воссозданная финмодель (`ReconstructedFinancialModel`) содержит 855 формул и 16,960 ячеек.
Необходимо **валидировать точность** расчетов по сравнению с исходным Excel файлом.

**Критерии для диссертации:**
- Погрешность < 1% для всех ключевых KPI
- Валидация всех 97 периодов
- Проверка критичных блоков (Revenue, CAPEX, Cash Flow, Taxes, Financing)

---

## ЦЕЛЬ

Убедиться что Python-реализация финмодели дает **идентичные результаты** Excel файлу.

---

## ЗАДАЧИ

### 1. Создать валидатор (45-60 мин)

**Файл:** `backend/core/financial_model_validator.py`

```python
class FinancialModelValidator:
    def __init__(self, excel_path: str, model: ReconstructedFinancialModel):
        ...

    def validate_kpi(self) -> ValidationReport:
        """Сравнить NPV, IRR, LLCR, Net Profit"""
        ...

    def validate_time_series(self) -> ValidationReport:
        """Сравнить Revenue, CAPEX, Cash Flow по 97 периодам"""
        ...

    def validate_formulas_sample(self, sample_size: int = 100) -> ValidationReport:
        """Проверить случайную выборку формул"""
        ...

    def generate_report(self) -> Dict[str, Any]:
        """Итоговый отчет с метриками точности"""
        return {
            "kpi_errors": {...},
            "time_series_errors": {...},
            "formula_errors": {...},
            "max_error_percent": 0.5,  # max погрешность
            "passed": True  # < 1%
        }
```

**Что проверять:**

1. **KPI (4 показателя):**
   - NPV: Excel vs Python
   - IRR: Excel vs Python
   - LLCR: Excel vs Python
   - Net Profit: Excel vs Python

2. **Временные ряды (97 периодов):**
   - Revenue по периодам
   - CAPEX по периодам
   - Operating Cash Flow по периодам
   - Net Cash Flow по периодам

3. **Случайная выборка формул (100 шт):**
   - Взять 100 случайных ячеек с формулами
   - Сравнить Excel значение vs Python значение
   - Рассчитать % погрешности

**Формула погрешности:**
```python
error_percent = abs(excel_value - python_value) / abs(excel_value) * 100
```

---

### 2. Написать тесты (30-40 мин)

**Файл:** `backend/tests/test_financial_model_validation.py`

```python
def test_kpi_accuracy():
    """NPV, IRR, LLCR, Net Profit < 1% error"""
    validator = FinancialModelValidator(...)
    report = validator.validate_kpi()
    assert report["max_error_percent"] < 1.0

def test_time_series_accuracy():
    """Revenue, CAPEX по 97 периодам < 1% error"""
    ...

def test_formula_sample_accuracy():
    """100 случайных формул < 1% error"""
    ...

def test_critical_blocks():
    """Критичные блоки: Taxes, Financing, Debt Service"""
    ...
```

**Цель:** Все тесты должны пройти с погрешностью < 1%

---

### 3. Создать отчет валидации (20-30 мин)

**Файл:** `agents/executor/REPORTS/report_20251120_fm_validation.md`

**Структура:**

```markdown
## Валидация финмодели

### KPI точность
| Показатель | Excel | Python | Error % |
|------------|-------|--------|---------|
| NPV        | 2.74B | 2.73B  | 0.4%    |
| IRR        | 2.57% | 2.58%  | 0.4%    |
| LLCR       | 1.23  | 1.23   | 0.0%    |
| Net Profit | 5.87B | 5.86B  | 0.2%    |

### Временные ряды (97 периодов)
- Revenue: max error 0.3%
- CAPEX: max error 0.5%
- Cash Flow: max error 0.4%

### Случайная выборка (100 формул)
- Median error: 0.1%
- Max error: 0.8%
- Формул с error > 1%: 0

### Критичные блоки
- Taxes: ✅ 0.2% error
- Financing: ✅ 0.3% error
- Debt Service: ✅ 0.1% error

### Заключение
✅ Воссозданная финмодель **валидна** (погрешность < 1%)
```

---

### 4. Исправить ошибки если нужно (30-40 мин)

Если валидация покажет ошибки > 1%:

1. Проанализировать где погрешность
2. Проверить `formula_parser_v3.py`
3. Проверить `reconstructed_financial_model.py`
4. Исправить и перепроверить

**Возможные причины ошибок:**
- Неправильная конвертация формул (IF, SUM, IRR)
- Округление чисел
- Порядок вычислений (dependency graph)
- Пропущенные ячейки

---

## КРИТЕРИИ ПРИЕМКИ

✅ Validator создан и работает
✅ Все тесты проходят (4/4)
✅ Погрешность KPI < 1%
✅ Погрешность временных рядов < 1%
✅ Отчет валидации создан
✅ Исправлены все ошибки > 1%

---

## ФАЙЛЫ К СОЗДАНИЮ

```
disser/backend/
├── core/
│   └── financial_model_validator.py ✅ NEW (200-250 строк)
├── tests/
│   └── test_financial_model_validation.py ✅ NEW (4 теста)
└── agents/executor/REPORTS/
    └── report_20251120_fm_validation.md ✅ NEW
```

---

## ЗАВИСИМОСТИ

- `ReconstructedFinancialModel` - готова
- `openpyxl` - установлен
- `pandas` - установлен
- Excel файл: `disser/backend/data/Финмодель JOIS.xlsx`

---

## КОМАНДЫ ДЛЯ ПРОВЕРКИ

```bash
# Запустить валидацию
cd disser
python -m backend.core.financial_model_validator

# Запустить тесты
cd disser
python -m pytest backend/tests/test_financial_model_validation.py -v

# Должно быть:
# ✅ 4 passed
# ✅ Max error < 1%
```

---

## ВАЖНО ДЛЯ ДИССЕРТАЦИИ

Этот шаг **критичен** для научной обоснованности:
- Доказывает корректность воссоздания модели
- Подтверждает точность расчетов
- Необходим для защиты диссертации

**Без валидации < 1% — модель не может считаться научно достоверной.**

---

## СЛЕДУЮЩИЙ ШАГ ПОСЛЕ ВАЛИДАЦИИ

Если валидация прошла успешно:
- Задача 6: Подготовка к защите (документация, демо-сценарий, экспорт)

---

**НАЧИНАЙ С ВАЛИДАТОРА. ФОКУС НА ТОЧНОСТЬ.**







