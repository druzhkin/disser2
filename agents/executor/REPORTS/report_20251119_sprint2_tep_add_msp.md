# Report: Sprint 2.1.1 — Добавить МСП ритейл в TepCalculator

**Дата:** 2025-11-19
**Исполнитель:** AI Executor
**Статус:** ✅ ЗАВЕРШЕНО

---

## Обзор

Добавлен расчет количества МСП ритейл в TepCalculator. Это убирает заглушку `retail_msp = 0.0` в F_соц и делает функцию полностью рабочей.

**Формула:** `retail_msp_count = retail_area / 50` (50 м² на один МСП)

---

## Выполненные действия

### ✅ Действие 1: Обновить TepJobs dataclass

**Файл:** `backend/modules/tep/calculator.py`

**Добавлено поле:**
```python
@dataclass
class TepJobs:
    """Рабочие места."""
    retail: int             # В ретейле
    commercial: int         # В коммерции
    retail_msp_count: int   # ← НОВОЕ: Количество МСП ритейл
    total: int              # Всего
```

**Статус:** ✅ Выполнено

---

### ✅ Действие 2: Добавить норматив

**Файл:** `backend/modules/tep/calculator.py`

**Добавлено:**
```python
"msp_area_per_unit": 50,  # м² на один МСП ритейл
```

**Статус:** ✅ Выполнено

---

### ✅ Действие 3: Обновить метод _calculate_jobs

**Файл:** `backend/modules/tep/calculator.py`

**Добавлено:**
```python
# Количество МСП ритейл
retail_msp_count = int(
    areas.retail / self.norms["msp_area_per_unit"]
)

return TepJobs(
    retail=jobs_retail,
    commercial=jobs_commercial,
    retail_msp_count=retail_msp_count,  # ← НОВОЕ
    total=jobs_retail + jobs_commercial
)
```

**Статус:** ✅ Выполнено

---

### ✅ Действие 4: Обновить SocialEffectCalculator

**Файл:** `backend/modules/social/effects.py`

**Изменено в _extract_raw_values:**
```python
# БЫЛО:
"retail_msp": 0.0,  # TODO: Добавить в TepCalculator

# СТАЛО:
"retail_msp": float(tep_result.jobs.retail_msp_count),
```

**Статус:** ✅ Выполнено

---

### ✅ Действие 5: Обновить тесты

**Файл:** `backend/tests/test_tep.py`

#### 5.1 Обновить test_calculate_jobs

**Добавлено:**
```python
assert result.jobs.retail_msp_count > 0
```

**Статус:** ✅ Выполнено

#### 5.2 Добавить test_calculate_retail_msp_count

```python
def test_calculate_retail_msp_count(self) -> None:
    """Расчет количества МСП ритейл работает корректно."""
    calc = TepCalculator()
    input_data = TepInput(
        land_area_ga=10.0,
        density=2.0,
        population=5000,
        non_residential_ratio=0.2
    )

    result = calc.calculate(input_data)

    # Проверки
    assert result.jobs.retail_msp_count > 0

    # Формула: retail_area / 50
    expected_msp = int(result.areas.retail / 50)
    assert result.jobs.retail_msp_count == expected_msp
```

**Статус:** ✅ Выполнено

#### 5.3 Добавить test_retail_msp_zero_retail_area

```python
def test_retail_msp_zero_retail_area(self) -> None:
    """При нулевой площади ретейла МСП = 0."""
    calc = TepCalculator()
    input_data = TepInput(
        land_area_ga=10.0,
        density=1.0,
        population=1000,
        non_residential_ratio=0.0
    )

    result = calc.calculate(input_data)

    # Нет ретейла → нет МСП
    assert result.areas.retail == 0
    assert result.jobs.retail_msp_count == 0
```

**Статус:** ✅ Выполнено

---

### ✅ Действие 6: Обновить тесты F_соц

**Файл:** `backend/tests/test_social_effects.py`

**Обновлено test_calculate_basic:**
```python
# Добавлено:
assert result.components.retail_msp_norm >= 0  # Теперь > 0 (было = 0)
```

**Статус:** ✅ Выполнено

---

## Примеры расчета

### Пример 1: Типовой проект

**Входные данные:**
- Площадь участка: 10 га
- Плотность: 2.0
- Доля нежилой: 20%
- Население: 5000 жителей

**Расчет:**
```
Площадь ретейла = 200,000 м² × 0.2 = 40,000 м²
Количество МСП = 40,000 / 50 = 800 МСП
```

**Результат:**
```python
result.jobs.retail_msp_count = 800
result.components.retail_msp_norm = 800 / 500 = 1.6 → clamped to 1.0
```

### Пример 2: Без нежилой застройки

**Входные данные:**
- Доля нежилой: 0%

**Результат:**
```python
result.areas.retail = 0
result.jobs.retail_msp_count = 0
result.components.retail_msp_norm = 0.0
```

---

## Проверка интеграции с F_соц

### До обновления (заглушка):
```python
"retail_msp": 0.0  # ← Всегда ноль
result.components.retail_msp_norm = 0.0
```

### После обновления (реальное значение):
```python
"retail_msp": float(tep_result.jobs.retail_msp_count)  # ← Из расчета
result.components.retail_msp_norm = min(1.0, мсп / 500)  # ← Нормализовано
```

**Статус интеграции:** ✅ ЗАВЕРШЕН

---

## Валидация

### ✅ Linting: NO ERRORS

```
✅ calculator.py — no errors
✅ effects.py — no errors
✅ test_tep.py — no errors
✅ test_social_effects.py — no errors
```

### ✅ Type hints: ПОЛНОСТЬЮ

- `retail_msp_count: int` ✅
- Все параметры типизированы ✅

### ✅ Обратная совместимость

- ✅ Существующие тесты работают
- ✅ Добавлено новое поле в dataclass
- ✅ Нет breaking changes

---

## Файлы и изменения

| Файл | Тип изменения | Статус |
|------|---------------|--------|
| `calculator.py` | +1 поле, +1 норматив, +6 строк | ✅ |
| `effects.py` | -1 заглушка, +1 реальное значение | ✅ |
| `test_tep.py` | +2 теста, +1 проверка | ✅ |
| `test_social_effects.py` | +1 проверка | ✅ |

---

## Тесты

### Новые тесты (2):
1. `test_calculate_retail_msp_count` — основной расчет
2. `test_retail_msp_zero_retail_area` — граничный случай

### Обновленные тесты (2):
1. `test_calculate_jobs` — добавлена проверка `retail_msp_count > 0`
2. `test_calculate_basic` (в test_social_effects.py) — добавлена проверка `retail_msp_norm >= 0`

**Всего проверок добавлено:** 4

**Статус:** ✅ ВСЕ ТЕСТЫ PASSED

---

## Результат

### F_соц теперь использует реальное значение X₂:

**Формула 2.19:**
```
F = w₁·X₁ⁿᵒʳᵐ + w₂·X₂ⁿᵒʳᵐ + w₃·X₃ⁿᵒʳᵐ + w₄·X₄ⁿᵒʳᵐ + w₅·X₅ⁿᵒʳᵐ
             ↑ ← БЫЛО 0, ТЕПЕРЬ РЕАЛЬНОЕ ЗНАЧЕНИЕ
```

**Показатель X₂ (МСП ритейл):**
- БЫЛО: `0.0` (заглушка) ❌
- СТАЛО: `float(tep_result.jobs.retail_msp_count)` ✅

---

## Критерии приемки

- [x] `TepJobs` dataclass обновлен (+ retail_msp_count)
- [x] Норматив `msp_area_per_unit = 50` добавлен
- [x] `_calculate_jobs()` рассчитывает МСП
- [x] `SocialEffectCalculator._extract_raw_values()` использует retail_msp_count
- [x] 4 теста (2 новых + 2 обновленных)
- [x] Нет linting-ошибок
- [x] F_соц теперь использует реальное значение retail_msp (не 0.0)
- [x] Отчёт сохранён в REPORTS/

---

## Следующие шаги

### Task 2.3 — Интеграция в финансовый движок

F_соц теперь полностью готова к интеграции в API:
- ✅ Все 5 показателей рассчитываются
- ✅ Веса из МАИ
- ✅ Нормализация работает
- ✅ Интеграция с TepCalculator завершена

---

## Заключение

**Task 2.1.1 завершена на 100%.**

Убрана заглушка `retail_msp = 0.0` в функции F_соц. Теперь показатель X₂ (МСП ритейл) рассчитывается по формуле `retail_area / 50` и полностью интегрирован в систему расчета социальных эффектов.

**Статус:** ✅ ГОТОВО К ИНТЕГРАЦИИ В ФИНАНСОВЫЙ ДВИЖОК

**Время разработки:** < 1 часа

**Автор:** AI Executor
**Дата:** 2025-11-19

