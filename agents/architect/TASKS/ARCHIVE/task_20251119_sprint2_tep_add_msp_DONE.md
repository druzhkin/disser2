# Task 2025-11-19: Sprint 2.1.1 — Добавить МСП ритейл в TepCalculator

## Summary

Добавить расчет количества МСП ритейл в модуль TepCalculator. Сейчас в F_соц показатель `retail_msp` = 0.0 (заглушка). Нужно реализовать расчет по формуле: `retail_msp_count = retail_area / 50` (50 м² на один МСП).

## Analysis

### Проблема

1. Task 2.2 FINAL реализована с заглушкой `retail_msp = 0.0`
2. В TepCalculator отсутствует расчет количества МСП ритейл
3. Это один из 5 показателей F_соц (X₂ в формуле 2.19)
4. Без этого показателя F_соц работает неполностью

### Почему это важно

- **Диссертация:** МСП ритейл — один из 5 показателей табл. 2.10
- **F_соц:** Сейчас X₂ = 0, что снижает точность расчета
- **Корректность:** Нужно заполнить пробел

### Формула

```
retail_msp_count = retail_area / 50

где:
- retail_area — площадь ретейла (м²)
- 50 — средняя площадь на один МСП (м²)
```

**Источник:** Экспертная оценка (можно корректировать)

---

## Actions

### 1. Обновить `backend/modules/tep/calculator.py`

#### 1.1. Обновить TepJobs dataclass

```python
@dataclass
class TepJobs:
    """Рабочие места."""
    retail: int             # В ретейле
    commercial: int         # В коммерции
    retail_msp_count: int   # ← НОВОЕ: Количество МСП ритейл
    total: int              # Всего
```

#### 1.2. Добавить норматив

```python
NORMS = {
    # ... существующие нормы
    "msp_area_per_unit": 50,  # м² на один МСП ритейл
}
```

#### 1.3. Обновить метод _calculate_jobs

```python
def _calculate_jobs(self, areas: TepAreas) -> TepJobs:
    """Расчет количества рабочих мест."""
    jobs_retail = int(
        areas.retail / 100 * self.norms["jobs_per_100m2_retail"]
    )
    jobs_commercial = int(
        areas.commercial / 100 * self.norms["jobs_per_100m2_commercial"]
    )

    # НОВОЕ: Количество МСП ритейл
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

---

### 2. Обновить `backend/modules/social/effects.py`

#### 2.1. Изменить _extract_raw_values

```python
def _extract_raw_values(self, tep_result: TepResult) -> Dict[str, float]:
    """Извлечь исходные значения из TepResult."""
    return {
        "education": float(
            tep_result.social_infra.school_places +
            tep_result.social_infra.kindergarten_places
        ),
        "retail_msp": float(tep_result.jobs.retail_msp_count),  # ← ИЗМЕНЕНО (было 0.0)
        "jobs": float(tep_result.jobs.total),
        "sport": tep_result.social_infra.sport_area,
        "medical": tep_result.social_infra.medical_area,
    }
```

---

### 3. Обновить `backend/tests/test_tep.py`

#### 3.1. Добавить тест для МСП

```python
def test_calculate_retail_msp_count(self):
    """Расчет количества МСП ритейл работает корректно."""
    calc = TepCalculator()
    input_data = TepInput(
        land_area_ga=10.0,
        density=2.0,
        population=5000,
        non_residential_ratio=0.2  # 20% нежилой
    )

    result = calc.calculate(input_data)

    # Проверки
    assert result.jobs.retail_msp_count > 0

    # Формула: retail_area / 50
    expected_msp = int(result.areas.retail / 50)
    assert result.jobs.retail_msp_count == expected_msp
```

#### 3.2. Обновить тест test_calculate_jobs

```python
def test_calculate_jobs(self):
    """Расчет рабочих мест работает корректно."""
    calc = TepCalculator()
    input_data = TepInput(
        land_area_ga=10.0,
        density=2.0,
        population=5000,
        non_residential_ratio=0.2
    )

    result = calc.calculate(input_data)

    assert result.jobs.total > 0
    assert result.jobs.retail > 0
    assert result.jobs.commercial > 0
    assert result.jobs.retail_msp_count > 0  # ← НОВАЯ ПРОВЕРКА
    assert result.jobs.total == result.jobs.retail + result.jobs.commercial
```

#### 3.3. Добавить тест граничного случая

```python
def test_retail_msp_zero_retail_area(self):
    """При нулевой площади ретейла МСП = 0."""
    calc = TepCalculator()
    input_data = TepInput(
        land_area_ga=10.0,
        density=1.0,
        population=1000,
        non_residential_ratio=0.0  # Нет нежилой застройки
    )

    result = calc.calculate(input_data)

    # Нет ретейла → нет МСП
    assert result.areas.retail == 0
    assert result.jobs.retail_msp_count == 0
```

---

### 4. Обновить `backend/tests/test_social_effects.py`

#### 4.1. Обновить тест test_calculate_basic

```python
def test_calculate_basic(self):
    """Базовый расчет F_соц работает."""
    tep_calc = TepCalculator()
    tep_input = TepInput(
        land_area_ga=10.0,
        density=2.0,
        population=5000,
        non_residential_ratio=0.15
    )
    tep_result = tep_calc.calculate(tep_input)

    social_calc = SocialEffectCalculator()
    result = social_calc.calculate(tep_result)

    # Проверки
    assert 0 <= result.F_social <= 1
    assert result.components.retail_msp_norm >= 0  # ← ТЕПЕРЬ > 0 (было = 0)
```

---

### 5. Обновить `backend/docs/TEP_NORMS.md`

Добавить раздел:

```markdown
## МСП ритейл

| Параметр | Значение | Источник |
|----------|----------|----------|
| Площадь на один МСП | 50 м² | Экспертная оценка |

**Формула:**
```
retail_msp_count = retail_area / 50
```

**Пример:**
```
Площадь ретейла: 5000 м²
Количество МСП: 5000 / 50 = 100 МСП
```

**Примечание:** Коэффициент 50 м² можно корректировать в зависимости от типа проекта.
```

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint2_tep_add_msp.md`

**В отчёте должны быть:**

1. ✅ Статус выполнения каждого действия
2. ✅ Изменения в `calculator.py`
3. ✅ Изменения в `effects.py`
4. ✅ 3 новых/обновленных теста
5. ✅ Обновление документации
6. ✅ Проверка интеграции с F_соц

---

## Constraints

- **Max files:** 4 файла (calculator.py, effects.py, test_tep.py, test_social_effects.py)
- **No breaking changes:** Обратная совместимость
- **No pytest run:** Только структура кода
- **Type hints:** Везде
- **PEP 8:** Следовать

---

## Acceptance Criteria

- [ ] `TepJobs` dataclass обновлен (+ retail_msp_count)
- [ ] Норматив `msp_area_per_unit = 50` добавлен
- [ ] `_calculate_jobs()` рассчитывает МСП
- [ ] `SocialEffectCalculator._extract_raw_values()` использует retail_msp_count
- [ ] 3 теста (новый + 2 обновленных)
- [ ] Документация обновлена
- [ ] Нет linting-ошибок
- [ ] F_соц теперь использует реальное значение retail_msp (не 0.0)
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-20 (сегодня)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 2.1 — TepCalculator (ВЫПОЛНЕНО)
- ✅ Task 2.2 FINAL — F_соц (ВЫПОЛНЕНО)

**Блокирует задачи:**
- 2.3 — API интеграция (желательно, но не критично)

---

**Приоритет:** 🟡 P1 (важно для полноты F_соц)

**Сложность:** Easy (1-2 часа работы)

**Важность:** Завершить начатое (убрать заглушку 0.0)

