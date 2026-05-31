# СТАТУС: Интеграция AreaOptimizer

**Дата:** 26 января 2026
**Прогресс:** 75% (формулы готовы, API изменен, требуется доработка)

---

## ЧТО СДЕЛАНО ✅

### 1. Формулы 2.20-2.23 реализованы
- `area_optimizer.py` создан
- Все 8 тестов формул прошли
- Формулы работают корректно

### 2. API адаптирован под реальные расчеты
- Убран `min_irr` (нет финансового калькулятора)
- Добавлен `max_total_area` (ограничение по площади)
- `optimize()` принимает callback функцию `f_social_calculator`

### 3. Созданы вспомогательные методы для интеграции
- `_get_base_social_areas_for_optimizer()` - базовые площади
- `_get_priority_ranks_for_optimizer()` - ранги из весов МАИ
- `optimize_with_area_algorithm()` - метод оптимизации
- `_create_scenario_from_areas_dict()` - создание сценария

**Файл:** `balance_optimizer_area_methods.py` (требует интеграции в основной файл)

---

## ТЕКУЩАЯ ПРОБЛЕМА ❌

`AreaOptimizer.optimize()` теперь принимает:
```python
f_social_calculator: Callable[[Dict[str, float]], float]
```

Нужно создать wrapper для `SocialEffectCalculator`:
```python
def calculate_f_social_for_areas(areas: Dict[str, float]) -> float:
    """Wrapper для SocialEffectCalculator."""
    # Создать TepResult из площадей
    # Вызвать social_calc.calculate(tep_result)
    # Вернуть F_social
```

---

## ЧТО ТРЕБУЕТСЯ

### 1. Создать wrapper для SocialEffectCalculator ⏳

**Опция A:** В `BalanceOptimizer` создать метод-wrapper:
```python
def _calculate_f_social_from_areas(self, areas: Dict[str, float]) -> float:
    """
    Рассчитывает F_соц из словаря площадей.

    Args:
        areas: {"education": 3000, "medical": 1537, ...}

    Returns:
        F_social (float)
    """
    # 1. Создать TepInput
    tep_input = TepInput(
        land_area_ga=self.land_area_ga,
        density=self.density,
        population=self.population,
        non_residential_ratio=self.non_residential_ratio,
        infrastructure_distances=self.infrastructure_distances
    )

    # 2. Рассчитать TepResult
    tep_result = self.tep_calc.calculate(tep_input)

    # 3. Переопределить площади социальных объектов
    # (TepResult рассчитывает их по нормативам, но мы хотим использовать
    #  площади из AreaOptimizer)
    # ПРОБЛЕМА: TepResult иммутабельный (dataclass)

    # 4. Рассчитать F_social
    social_result = self.social_calc.calculate(tep_result)
    return social_result.F_social
```

**Опция B:** Изменить `SocialEffectCalculator.calculate()` чтобы принимал площади напрямую:
```python
def calculate_from_areas(self, areas: Dict[str, float]) -> SocialEffectResult:
    """Рассчитать F_соц из площадей без TepResult."""
    # ...
```

**Рекомендация:** Опция A проще

### 2. Обновить тесты E2E

- Создать wrapper в тестах
- Передавать в `optimizer.optimize(f_social_calculator=wrapper)`
- Проверить что оптимизация работает

### 3. Интегрировать методы в `balance_optimizer.py`

- Скопировать методы из `balance_optimizer_area_methods.py`
- Добавить в конец класса `BalanceOptimizer`

---

## АРХИТЕКТУРА (текущая)

```
BalanceOptimizer
    ↓
optimize_with_area_algorithm()
    ↓
AreaOptimizer(
    base_areas=_get_base_social_areas_for_optimizer(),
    ranks=_get_priority_ranks_for_optimizer(),
    max_total_area=land_area * coeff
)
    ↓
optimize(f_social_calculator=wrapper)
    ↓
для каждого N:
    new_areas = calculate_new_areas(n)  ← Формулы 2.20-2.23
    f_social = f_social_calculator(new_areas)  ← Wrapper → SocialEffectCalculator
    if total_area > max → break

    оптимальное N с максимальным F_соц
```

---

## СЛЕДУЮЩИЕ ШАГИ

1. **Создать wrapper в `BalanceOptimizer`** (30 мин)
   - Метод `_calculate_f_social_from_areas()`
   - Обработка иммутабельности `TepResult`

2. **Обновить E2E тесты** (15 мин)
   - Использовать wrapper
   - Запустить тесты
   - Проверить результаты

3. **Интегрировать методы** (15 мин)
   - Скопировать из `balance_optimizer_area_methods.py`
   - Добавить в `balance_optimizer.py`
   - Проверить импорты

4. **Финальные тесты** (30 мин)
   - Запустить все тесты
   - Проверить метрики
   - Документация

---

## МЕТРИКИ (ожидаемые)

| Метрика | Цель | Текущий статус |
|---------|------|----------------|
| Тестов формул | 8 | ✅ 8/8 PASSED |
| Тестов E2E | 3+ | ⏳ 1/3 PASSED (требует wrapper) |
| Рост F_соц | 2.0x+ | ⏳ Требует тестирования |
| Интеграция | 100% | ⏳ 75% (требует wrapper) |

---

## ФАЙЛЫ

**Созданные:**
- `backend/modules/optimizer/area_optimizer.py` ✅
- `backend/tests/test_area_optimizer_formulas.py` ✅
- `backend/tests/test_area_optimizer_e2e_real.py` ⏳
- `backend/modules/optimizer/balance_optimizer_area_methods.py` ✅

**Требуют изменения:**
- `backend/modules/optimizer/balance_optimizer.py` - добавить методы

---

**Статус:** ⏳ В ПРОЦЕССЕ (требует wrapper для SocialEffectCalculator)
**Блокер:** Необходимо создать bridge между Dict[str, float] и TepResult

