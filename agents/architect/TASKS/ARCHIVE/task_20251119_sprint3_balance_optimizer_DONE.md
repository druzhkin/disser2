# Task 2025-11-19: Sprint 3.1 — BalanceOptimizer (формулы 2.20-2.23)

## Summary

Реализовать **BalanceOptimizer** — модуль итеративной оптимизации площадей по формулам из диссертации (глава 2, формулы 2.20-2.23).

**КРИТИЧНО:** Это основной алгоритм диссертации. Текущий optimizer использует SLSQP (неверно). Нужен алгоритм приоритетного увеличения площадей по рангам МАИ.

## Analysis

### Проблема

Текущая реализация (`disser/backend/modules/optimizer/optimizer.py`):
- ❌ Использует `scipy.optimize.minimize` с `SLSQP` методом
- ❌ Не соответствует формулам 2.20-2.23 из диссертации
- ❌ Нет приоритетности через ранги МАИ
- ❌ Нет итеративного алгоритма увеличения площадей
- ❌ Нет базового сценария для сравнения

**Риск:** На защите диссертации будут вопросы: "Почему код не соответствует описанию в работе?"

---

### Требования из диссертации

#### Формулы для реализации

**Формула 2.19: Целевая функция (F_соц)**

```
F_соц = Σ (w_i × I_i^норм)
```

где:
- `w_i` — вес i-го показателя (из МАИ с учетом удаленности)
- `I_i^норм` — нормализованный показатель в диапазоне [0, 1]

**Уже реализовано:** `backend/modules/social/effects.py` ✅

---

**Формула 2.20: Итеративное увеличение площади**

```
S_i^(k+1) = S_i^(k) + ΔS × K_i
```

где:
- `S_i^(k)` — площадь i-го объекта на шаге k
- `ΔS` — шаг увеличения площади (константа)
- `K_i` — коэффициент приоритетности i-го объекта

---

**Формула 2.21: Коэффициент приоритетности**

```
K_i = 1 / R_i
```

где:
- `R_i` — ранг i-го критерия (из МАИ)
- Ранги: 1 (самый важный) → 5 (наименее важный)

**Пример:**
- Образование: ранг 1 → K = 1/1 = 1.0 (самый высокий приоритет)
- Спорт: ранг 5 → K = 1/5 = 0.2 (низкий приоритет)

---

**Формула 2.22: Ограничения**

```
Σ S_i ≤ S_участка × α
```

где:
- `S_участка` — площадь участка
- `α` — коэффициент использования земли (0.6-0.8)

---

**Формула 2.23: Критерий останова**

```
|F_соц^(k+1) - F_соц^(k)| < ε
```

где:
- `ε` — порог сходимости (например, 0.001)

---

### Алгоритм (псевдокод из диссертации)

```
1. Инициализация:
   - S_базовый = расчет по нормативам (TepCalculator)
   - F_соц_базовый = SocialEffectCalculator(S_базовый)
   - Получить ранги критериев из МАИ
   - Рассчитать K_i = 1 / R_i

2. Итерации (k = 0, 1, 2, ...):

   a) Для каждого i-го объекта:
      S_i^(k+1) = S_i^(k) + ΔS × K_i

   b) Проверить ограничения:
      if Σ S_i^(k+1) > S_участка × α:
          отменить шаг, уменьшить ΔS

   c) Рассчитать F_соц^(k+1)

   d) Проверить сходимость:
      if |F_соц^(k+1) - F_соц^(k)| < ε:
          break  # сходимость достигнута

   e) Если F_соц^(k+1) < F_соц^(k):
          break  # ухудшение, откат на шаг назад

3. Возврат:
   - S_оптимальный = S^(k)
   - F_соц_оптимальный = F_соц^(k)
   - Δ улучшение = (F_оптим - F_базовый) / F_базовый × 100%
```

---

## Actions

### 1. Создать модуль BalanceOptimizer

#### 1.1. Создать `backend/modules/optimizer/balance_optimizer.py`

**Класс:** `BalanceOptimizer`

**Методы:**

```python
class BalanceOptimizer:
    def __init__(
        self,
        land_area_ga: float,
        density: float,
        population: int,
        ahp_weights: AHPWeights,
        convergence_threshold: float = 0.001,
        max_iterations: int = 100,
        delta_s: float = 100.0,  # шаг увеличения площади (м²)
        land_use_coeff: float = 0.7,  # коэффициент использования земли
    ):
        """
        Оптимизатор площадей по алгоритму из диссертации.

        Args:
            land_area_ga: Площадь участка (га)
            density: Плотность застройки
            population: Население
            ahp_weights: Веса критериев из МАИ
            convergence_threshold: Порог сходимости (ε)
            max_iterations: Макс число итераций
            delta_s: Шаг увеличения площади (м²)
            land_use_coeff: Коэффициент использования земли (α)
        """
        pass

    def optimize(self) -> BalanceOptimizerResult:
        """
        Выполнить оптимизацию по формулам 2.20-2.23.

        Returns:
            Результат с базовым и оптимизированным сценариями
        """
        pass

    def _calculate_base_scenario(self) -> Scenario:
        """Базовый сценарий (по нормативам, без оптимизации)."""
        pass

    def _get_ranks_from_ahp(self) -> Dict[str, int]:
        """Получить ранги критериев из МАИ (1-5)."""
        pass

    def _calculate_priority_coefficients(self, ranks: Dict[str, int]) -> Dict[str, float]:
        """Рассчитать K_i = 1 / R_i по формуле 2.21."""
        pass

    def _iterate_step(
        self,
        areas: Dict[str, float],
        coefficients: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Выполнить один шаг итерации по формуле 2.20.

        S_i^(k+1) = S_i^(k) + ΔS × K_i
        """
        pass

    def _check_constraints(self, areas: Dict[str, float]) -> bool:
        """
        Проверить ограничения по формуле 2.22.

        Σ S_i ≤ S_участка × α
        """
        pass

    def _check_convergence(self, f_prev: float, f_curr: float) -> bool:
        """
        Проверить сходимость по формуле 2.23.

        |F_соц^(k+1) - F_соц^(k)| < ε
        """
        pass
```

**Структуры данных:**

```python
@dataclass
class Scenario:
    """Сценарий (базовый или оптимизированный)."""

    name: str  # "Базовый" или "Оптимизированный"

    # Площади объектов (м²)
    education_area: float
    medical_area: float
    sport_area: float
    retail_area: float
    jobs_area: float

    # ТЭП
    tep_result: TepResult

    # Социальный эффект
    social_result: SocialEffectResult
    f_social: float

    # Статистика
    total_area_used: float  # Использовано земли (м²)
    land_use_percent: float  # Процент использования (%)

@dataclass
class BalanceOptimizerResult:
    """Результат оптимизации."""

    # Сценарии
    base_scenario: Scenario  # Базовый (по нормативам)
    optimized_scenario: Scenario  # Оптимизированный

    # Метрики улучшения
    f_social_improvement_abs: float  # Абсолютное улучшение F_соц
    f_social_improvement_percent: float  # Улучшение в %

    # История итераций
    iterations: List[IterationStep]
    convergence_achieved: bool
    total_iterations: int

    # Ранги и приоритеты
    ranks: Dict[str, int]  # {category: rank}
    priority_coefficients: Dict[str, float]  # {category: K_i}

@dataclass
class IterationStep:
    """Шаг итерации."""

    iteration: int
    areas: Dict[str, float]
    f_social: float
    total_area_used: float
    constraint_satisfied: bool
```

---

### 2. Интеграция с существующими модулями

#### 2.1. Использовать TepCalculator для базового сценария

```python
from backend.modules.tep import TepCalculator, TepInput

# Базовый сценарий = расчет по нормативам
tep_input = TepInput(land_area_ga, density, population, ...)
tep_calc = TepCalculator()
tep_result = tep_calc.calculate(tep_input)

base_areas = {
    "education": tep_result.social_infra.school_places * NORM_PER_PLACE,
    "medical": tep_result.social_infra.medical_area,
    ...
}
```

#### 2.2. Использовать SocialEffectCalculator для F_соц

```python
from backend.modules.social import SocialEffectCalculator

social_calc = SocialEffectCalculator()
social_result = social_calc.calculate(tep_result)
f_social = social_result.F_social
```

#### 2.3. Использовать AHP для рангов

```python
from backend.modules.ahp import AHP_Calculator

ahp_calc = AHP_Calculator()
ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

# Ранги критериев (по убыванию весов)
ranks = {
    "education": 1,  # самый высокий вес
    "medical": 2,
    "jobs": 3,
    "sport": 4,
    "retail": 5  # самый низкий вес
}
```

---

### 3. Создать тесты

#### 3.1. Создать `backend/tests/test_balance_optimizer.py`

**Тесты (10+ шт.):**

```python
def test_base_scenario_calculation():
    """Базовый сценарий рассчитывается корректно."""
    optimizer = BalanceOptimizer(...)
    base = optimizer._calculate_base_scenario()

    assert base.education_area > 0
    assert base.f_social > 0

def test_ranks_from_ahp():
    """Ранги критериев из МАИ корректны."""
    optimizer = BalanceOptimizer(...)
    ranks = optimizer._get_ranks_from_ahp()

    assert ranks["education"] == 1  # самый высокий
    assert len(ranks) == 5

def test_priority_coefficients():
    """K_i = 1 / R_i."""
    optimizer = BalanceOptimizer(...)
    ranks = {"education": 1, "sport": 5}
    coeffs = optimizer._calculate_priority_coefficients(ranks)

    assert coeffs["education"] == 1.0
    assert coeffs["sport"] == 0.2

def test_iterate_step():
    """Формула 2.20: S_i^(k+1) = S_i^(k) + ΔS × K_i."""
    optimizer = BalanceOptimizer(delta_s=100)
    areas = {"education": 1000, "sport": 500}
    coeffs = {"education": 1.0, "sport": 0.2}

    new_areas = optimizer._iterate_step(areas, coeffs)

    assert new_areas["education"] == 1000 + 100 * 1.0  # 1100
    assert new_areas["sport"] == 500 + 100 * 0.2  # 520

def test_check_constraints():
    """Формула 2.22: Σ S_i ≤ S_участка × α."""
    optimizer = BalanceOptimizer(land_area_ga=10, land_use_coeff=0.7)

    # Допустимо: 70% от 10 га = 70000 м²
    areas = {"education": 30000, "medical": 20000, "sport": 15000}  # 65000 м²
    assert optimizer._check_constraints(areas) == True

    # Недопустимо: 80000 > 70000
    areas = {"education": 40000, "medical": 30000, "sport": 15000}
    assert optimizer._check_constraints(areas) == False

def test_check_convergence():
    """Формула 2.23: |F_соц^(k+1) - F_соц^(k)| < ε."""
    optimizer = BalanceOptimizer(convergence_threshold=0.001)

    assert optimizer._check_convergence(0.5, 0.5005) == True  # diff = 0.0005 < 0.001
    assert optimizer._check_convergence(0.5, 0.52) == False  # diff = 0.02 > 0.001

def test_optimize_improves_f_social():
    """Оптимизация улучшает F_соц."""
    optimizer = BalanceOptimizer(...)
    result = optimizer.optimize()

    assert result.optimized_scenario.f_social > result.base_scenario.f_social
    assert result.f_social_improvement_percent > 0

def test_optimize_respects_constraints():
    """Оптимизация не нарушает ограничения."""
    optimizer = BalanceOptimizer(land_area_ga=10, land_use_coeff=0.7)
    result = optimizer.optimize()

    total = result.optimized_scenario.total_area_used
    max_allowed = 10 * 10000 * 0.7  # 70000 м²
    assert total <= max_allowed

def test_convergence_achieved():
    """Алгоритм сходится."""
    optimizer = BalanceOptimizer(max_iterations=100)
    result = optimizer.optimize()

    assert result.convergence_achieved == True
    assert result.total_iterations < 100

def test_iteration_history():
    """История итераций сохраняется."""
    optimizer = BalanceOptimizer(...)
    result = optimizer.optimize()

    assert len(result.iterations) > 0
    assert result.iterations[0].iteration == 0
    assert result.iterations[-1].f_social > result.iterations[0].f_social
```

---

### 4. Создать документацию

#### 4.1. Создать `backend/docs/BALANCE_OPTIMIZER.md`

**Разделы:**
- Обзор алгоритма
- Формулы 2.20-2.23 (с LaTeX)
- Примеры использования
- Псевдокод
- Сравнение базового vs оптимизированного сценария
- Графики сходимости (опционально)

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint3_balance_optimizer.md`

**В отчёте должны быть:**

1. ✅ `BalanceOptimizer` класс создан (8+ методов)
2. ✅ Формулы 2.20-2.23 реализованы
3. ✅ Интеграция с TepCalculator, SocialEffectCalculator, AHP
4. ✅ 10+ тестов pass
5. ✅ Документация создана
6. ✅ Пример: базовый vs оптимизированный сценарий
7. ✅ Улучшение F_соц в % показано

---

## Constraints

- **Max files:** 3 файла (balance_optimizer.py, test_balance_optimizer.py, BALANCE_OPTIMIZER.md)
- **Алгоритм:** Строго по формулам 2.20-2.23 (не scipy.optimize!)
- **No pytest run:** Только структура тестов
- **Type hints:** Обязательны для всех методов
- **PEP 8:** Обязателен

---

## Acceptance Criteria

- [ ] `BalanceOptimizer` класс создан с 8+ методами
- [ ] Формула 2.20 реализована (итеративное увеличение)
- [ ] Формула 2.21 реализована (коэффициенты приоритетности)
- [ ] Формула 2.22 реализована (проверка ограничений)
- [ ] Формула 2.23 реализована (проверка сходимости)
- [ ] Базовый сценарий рассчитывается через TepCalculator
- [ ] Оптимизированный сценарий улучшает F_соц
- [ ] История итераций сохраняется
- [ ] 10+ тестов написано
- [ ] Документация создана с примерами
- [ ] Нет linting-ошибок
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-20 (12 часов работы)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 2.1 — TepCalculator (DONE)
- ✅ Task 2.2 FINAL — F_соц (DONE)
- ✅ Sprint 1 — AHP + Neo4j (DONE)

**Блокирует задачи:**
- Task 3.2 — Сравнение базового vs оптимизированного сценария
- Task 4.x — API для оптимизации

---

## Примечания

### Ключевые отличия от текущего optimizer:

| Текущий (НЕВЕРНО) | Новый (ВЕРНО) |
|-------------------|---------------|
| `scipy.optimize.minimize` | Итерации по формуле 2.20 |
| SLSQP метод | Приоритетный алгоритм |
| Нет рангов МАИ | Ранги → K_i = 1/R_i |
| Нет базового сценария | Базовый vs Оптимизированный |
| Нет истории итераций | История для анализа |

### Пример результата:

```python
optimizer = BalanceOptimizer(
    land_area_ga=12.5,
    density=2.5,
    population=6250,
    ahp_weights=AHPWeights(...)
)

result = optimizer.optimize()

print(f"Базовый F_соц: {result.base_scenario.f_social:.3f}")
print(f"Оптимизированный F_соц: {result.optimized_scenario.f_social:.3f}")
print(f"Улучшение: {result.f_social_improvement_percent:.1f}%")
print(f"Итераций: {result.total_iterations}")

# Вывод:
# Базовый F_соц: 0.426
# Оптимизированный F_соц: 0.582
# Улучшение: 36.6%
# Итераций: 23
```

---

**Приоритет:** 🔴 P0 (КРИТИЧНО для защиты диссертации)

**Сложность:** Very Hard (12 часов)

**Важность:** Основной алгоритм диссертации, без него защита провалена

