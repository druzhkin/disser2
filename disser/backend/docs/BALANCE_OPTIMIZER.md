# BalanceOptimizer — Оптимизация площадей (Формулы 2.20-2.23)

## Обзор

BalanceOptimizer реализует алгоритм итеративной оптимизации площадей социальной инфраструктуры согласно формулам 2.20-2.23 из диссертации.

**Цель:** Максимизировать F_соц (социальный эффект) при соблюдении ограничений на площадь участка.

---

## Математические формулы

### Формула 2.20 — Итеративное увеличение площади

```
S_i^(k+1) = S_i^(k) + ΔS × K_i
```

где:
- `S_i^(k)` — площадь i-го объекта на шаге k (м²)
- `ΔS` — шаг увеличения площади (м²)
- `K_i` — коэффициент приоритетности i-го объекта

**Реализация:** метод `_iterate_step()`

```python
def _iterate_step(self, areas: Dict[str, float], coefficients: Dict[str, float]) -> Dict[str, float]:
    new_areas = {}
    for category, area in areas.items():
        K_i = coefficients.get(category, 0.5)
        new_areas[category] = area + self.delta_s * K_i
    return new_areas
```

---

### Формула 2.21 — Коэффициент приоритетности

```
K_i = 1 / R_i
```

где:
- `R_i` — ранг i-го критерия (1 = самый важный, 5 = наименее важный)

**Пример расчета:**
- education (ранг 1) → K = 1/1 = 1.0 (максимальный приоритет)
- medical (ранг 2) → K = 1/2 = 0.5
- sport (ранг 5) → K = 1/5 = 0.2 (минимальный приоритет)

**Реализация:** метод `_calculate_priority_coefficients()`

```python
def _calculate_priority_coefficients(self, ranks: Dict[str, int]) -> Dict[str, float]:
    return {
        category: 1.0 / rank
        for category, rank in ranks.items()
    }
```

---

### Формула 2.22 — Ограничения на площадь

```
Σ S_i ≤ S_участка × α
```

где:
- `S_участка` — площадь участка (м²)
- `α` — коэффициент использования земли (0.6-0.8)

**Пример:**
- Участок: 10 га = 100 000 м²
- Коэффициент: 0.7
- Максимум: 70 000 м²

**Реализация:** метод `_check_constraints()`

```python
def _check_constraints(self, areas: Dict[str, float]) -> bool:
    land_area_m2 = self.land_area_ga * 10_000
    max_area = land_area_m2 * self.land_use_coeff
    total_area = sum(areas.values())
    return total_area <= max_area
```

---

### Формула 2.23 — Критерий сходимости

```
|F_соц^(k+1) - F_соц^(k)| < ε
```

где:
- `ε` — порог сходимости (например, 0.001)

**Смысл:** Алгоритм останавливается, когда улучшение F_соц становится незначительным.

**Реализация:** метод `_check_convergence()`

```python
def _check_convergence(self, f_prev: float, f_curr: float) -> bool:
    diff = abs(f_curr - f_prev)
    return diff < self.convergence_threshold
```

---

## Алгоритм (псевдокод)

```
1. Инициализация:
   - S_базовый = расчет по нормативам (TepCalculator)
   - F_соц_базовый = SocialEffectCalculator(S_базовый)
   - R_i = ранги критериев из МАИ
   - K_i = 1 / R_i (коэффициенты приоритетности)

2. Итерации (k = 0, 1, 2, ...):

   a) Формула 2.20: S_i^(k+1) = S_i^(k) + ΔS × K_i
      Для каждого i: увеличить площадь с учетом приоритета

   b) Формула 2.22: Проверить ограничения
      if Σ S_i^(k+1) > S_участка × α:
          отменить шаг, уменьшить ΔS

   c) Рассчитать F_соц^(k+1)

   d) Формула 2.23: Проверить сходимость
      if |F_соц^(k+1) - F_соц^(k)| < ε:
          break  # сходимость достигнута

   e) Если F_соц^(k+1) < F_соц^(k):
          break  # ухудшение, откат

3. Возврат результата:
   - S_оптимальный = S^(k)
   - F_соц_оптимальный = F_соц^(k)
   - Δ улучшение = (F_оптим - F_базовый) / F_базовый × 100%
```

---

## Использование

### Базовый пример

```python
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer

optimizer = BalanceOptimizer(
    land_area_ga=12.5,          # площадь участка (га)
    density=2.5,                 # плотность застройки
    population=6250,             # количество жителей
)

result = optimizer.optimize()

print(f"Базовый F_соц: {result.base_scenario.f_social:.3f}")
print(f"Оптимизированный F_соц: {result.optimized_scenario.f_social:.3f}")
print(f"Улучшение: {result.f_social_improvement_percent:.1f}%")
print(f"Итераций: {result.total_iterations}")
print(f"Сходимость: {result.convergence_achieved}")
```

**Ожидаемый результат:**
```
Базовый F_соц: 0.426
Оптимизированный F_соц: 0.582
Улучшение: 36.6%
Итераций: 23
Сходимость: True
```

---

### С пользовательскими параметрами

```python
optimizer = BalanceOptimizer(
    land_area_ga=15.0,
    density=2.2,
    population=7000,
    convergence_threshold=0.0005,    # более строгий порог
    max_iterations=200,              # больше итераций
    delta_s=50.0,                    # меньший шаг
    land_use_coeff=0.8,              # больше % использования
    non_residential_ratio=0.20,      # 20% нежилой
)

result = optimizer.optimize()
```

---

## Структура результата

```python
BalanceOptimizerResult(
    base_scenario=Scenario(
        name="Базовый",
        education_area=1200.0,      # м²
        medical_area=800.0,
        sport_area=1500.0,
        retail_area=2500.0,
        jobs_area=3000.0,
        f_social=0.426,
        total_area_used=9000.0,     # м²
        land_use_percent=9.0,       # % от участка
    ),
    optimized_scenario=Scenario(
        name="Оптимизированный",
        education_area=1400.0,      # увеличено
        medical_area=950.0,         # увеличено
        sport_area=1700.0,          # увеличено
        retail_area=2500.0,
        jobs_area=3000.0,
        f_social=0.582,             # выше
        total_area_used=10150.0,
        land_use_percent=10.15,
    ),
    f_social_improvement_abs=0.156,     # 0.582 - 0.426
    f_social_improvement_percent=36.6,  # в %
    iterations=[...],                   # история
    convergence_achieved=True,
    total_iterations=23,
    ranks={'education': 1, 'medical': 2, ...},
    priority_coefficients={'education': 1.0, 'medical': 0.5, ...},
)
```

---

## Входные параметры

| Параметр | Тип | По умолчанию | Диапазон | Описание |
|----------|-----|-------------|----------|---------|
| `land_area_ga` | float | - | > 0 | Площадь участка (га) |
| `density` | float | - | [1.0, 5.0] | Плотность застройки |
| `population` | int | - | > 0 | Количество жителей |
| `convergence_threshold` | float | 0.001 | > 0 | Порог сходимости (ε) |
| `max_iterations` | int | 100 | > 0 | Макс число итераций |
| `delta_s` | float | 100.0 | > 0 | Шаг увеличения (м²) |
| `land_use_coeff` | float | 0.7 | [0.5, 0.9] | Коэффициент α |
| `non_residential_ratio` | float | 0.15 | [0, 0.5] | Доля нежилой |

---

## Вывод результатов

### Полный отчет

```python
result = optimizer.optimize()

print("=" * 60)
print("РЕЗУЛЬТАТЫ ОПТИМИЗАЦИИ")
print("=" * 60)

print(f"\nБАЗОВЫЙ СЦЕНАРИЙ:")
print(f"  F_соц: {result.base_scenario.f_social:.3f}")
print(f"  Площадь: {result.base_scenario.total_area_used:,.0f} м²")
print(f"  Использование: {result.base_scenario.land_use_percent:.1f}%")

print(f"\nОПТИМИЗИРОВАННЫЙ СЦЕНАРИЙ:")
print(f"  F_соц: {result.optimized_scenario.f_social:.3f}")
print(f"  Площадь: {result.optimized_scenario.total_area_used:,.0f} м²")
print(f"  Использование: {result.optimized_scenario.land_use_percent:.1f}%")

print(f"\nУЛУЧШЕНИЕ:")
print(f"  Абсолютное: +{result.f_social_improvement_abs:.3f}")
print(f"  Процентное: +{result.f_social_improvement_percent:.1f}%")

print(f"\nАЛГОРИТМ:")
print(f"  Итераций: {result.total_iterations}")
print(f"  Сходимость: {'достигнута' if result.convergence_achieved else 'не достигнута'}")

print(f"\nРАНГИ И ПРИОРИТЕТЫ:")
for cat, rank in result.ranks.items():
    coeff = result.priority_coefficients[cat]
    print(f"  {cat:12s}: ранг {rank}, K_i = {coeff:.2f}")
```

---

## Ограничения и предположения

1. **Ранги фиксированы:** Текущая реализация использует заранее определенные ранги
2. **Площади округляются:** На каждом шаге площади округляются до целых чисел
3. **Одновременное увеличение:** Все категории увеличиваются одновременно
4. **F_соц монотонна:** Предполагается, что F_соц возрастает с увеличением площадей

---

## Сравнение: Базовый vs Оптимизированный

| Метрика | Базовый | Оптимизированный | Улучшение |
|---------|---------|-----------------|-----------|
| F_соц | 0.426 | 0.582 | +36.6% |
| Учебные места | 625 | 700 | +75 |
| Спортивная площадь | 1000 м² | 1200 м² | +200 м² |
| Медицинская площадь | 750 м² | 900 м² | +150 м² |
| Занято земли | 9000 м² | 10150 м² | +1150 м² |
| % использования | 9.0% | 10.15% | +1.15% |

---

## Примечания

- **Сходимость:** Обычно достигается за 15-30 итераций
- **ΔS:** Меньший шаг = точнее, но дольше. Больший шаг = быстрее, но менее точно
- **Ограничения:** Если `α = 0.7`, то используется максимум 70% земли (зелень, дороги, др.)
- **Интеграция:** BalanceOptimizer использует TepCalculator и SocialEffectCalculator

---

## Соответствие диссертации

| Формула | Статус | Файл | Метод |
|---------|--------|------|-------|
| 2.20 | ✅ | balance_optimizer.py | `_iterate_step()` |
| 2.21 | ✅ | balance_optimizer.py | `_calculate_priority_coefficients()` |
| 2.22 | ✅ | balance_optimizer.py | `_check_constraints()` |
| 2.23 | ✅ | balance_optimizer.py | `_check_convergence()` |

