# Task 2025-11-18: Анализ и рефакторинг engine.py

## Summary

Модуль `disser/app/finance/engine.py` содержит критические проблемы:
- Дублирование бизнес-логики с `backend/core/finance_engine.py`
- Нарушение принципа единственной ответственности (SRP)
- Hardcoded константы в оптимизаторе
- Недостаточная обработка ошибок
- Отсутствие валидации входных данных оптимизации
- Неоптимальная структура функции `optimize_project` (273 строки)

## Analysis

### Проблема 1: Дублирование логики
- `disser/app/finance/engine.py` — устаревшая версия
- `backend/core/finance_engine.py` — актуальная версия
- Различные сигнатуры, разные зависимости
- Риск использования устаревшего API

### Проблема 2: Функция optimize_project (строки 60-273)
- Слишком большая функция (213 строк)
- 3 вложенные функции внутри
- Hardcoded веса социального эффекта (строки 91-96)
- Hardcoded распределение площадей (строки 85-88)
- Hardcoded границы оптимизации (строки 175-182)
- Отсутствие документации формул
- Магические числа: 0.8, 0.5, 0.3, 0.25, 0.2

### Проблема 3: Обработка ошибок
- `try-except` с общим `Exception` (строки 108, 120, 160, 189, 267)
- Штрафы возвращаются как числа без контекста
- Debug-принты в production коде (строки 109, 121, 161)
- Отсутствие логирования

### Проблема 4: Валидация входных данных
- Нет проверки `inp.site.area_ga > 0`
- Нет валидации границ `x[0]`, `x[1]` перед расчетом `social_share`
- Нет проверки `social_share >= 0` до создания `opt_request`

### Проблема 5: Тестирование
- Отсутствуют unit-тесты для `optimize_project`
- Нет тестов для граничных случаев оптимизации
- Нет проверки корректности социального эффекта

### Проблема 6: Архитектура
- Нарушение DRY: расчет долей дублируется 4 раза (строки 76-78, 133-141, 205-207, 230-231)
- Нет разделения на слои: бизнес-логика + оптимизация + форматирование в одной функции
- Нет инверсии зависимостей: прямой вызов `run_model`

## Actions

### 1. Удалить дубликат модуля
- Файл: `disser/app/finance/engine.py`
- Действие: Удалить файл
- Причина: Устаревший, дублирует функционал `backend/core/finance_engine.py`

### 2. Проверить использование удаляемого модуля
- Выполнить: `grep -r "from .engine import" disser/app/`
- Выполнить: `grep -r "from app.finance.engine import" disser/`
- Заменить импорты на актуальную версию

### 3. Проанализировать backend/core/finance_engine.py
- Проверить, содержит ли он функцию `optimize_project`
- Если нет — перенести с рефакторингом
- Если да — использовать существующую

### 4. Рефакторинг optimize_project (если нужно переносить)

#### 4.1. Вынести константы в конфигурацию
Создать файл `backend/core/optimization_config.py`:
```python
@dataclass
class SocialEffectWeights:
    schools: float = 0.3
    kindergartens: float = 0.25
    sport: float = 0.25
    clinics: float = 0.2

@dataclass
class InfrastructureDistribution:
    schools: float = 0.3
    kindergartens: float = 0.25
    sport: float = 0.25
    clinics: float = 0.2

@dataclass
class OptimizationBounds:
    residential_min: float = 0.3
    residential_max: float = 1.0
    commercial_min: float = 0.1
    commercial_max: float = 1.0
    sellable_min: float = 0.5
    sellable_max: float = 1.0
    price_min: float = 0.8
    price_max: float = 1.5
```

#### 4.2. Разбить optimize_project на модули
Создать `backend/modules/optimizer/social_effect.py`:
```python
class SocialEffectCalculator:
    def __init__(self, weights: SocialEffectWeights, distribution: InfrastructureDistribution):
        self.weights = weights
        self.distribution = distribution
    
    def calculate(self, x: np.ndarray, site_area_ga: float) -> float:
        """Расчет F_soc с документированной формулой."""
        pass
```

Создать `backend/modules/optimizer/constraints.py`:
```python
class FinancialConstraint:
    def __init__(self, min_irr: float = 0.12, min_npv: float = 0.0):
        self.min_irr = min_irr
        self.min_npv = min_npv
    
    def check(self, x: np.ndarray, inp: CalcRequest) -> float:
        """Проверка финансовых ограничений."""
        pass
```

Создать `backend/modules/optimizer/optimizer.py`:
```python
class ProjectOptimizer:
    def __init__(
        self,
        social_calc: SocialEffectCalculator,
        constraint: FinancialConstraint,
        bounds: OptimizationBounds
    ):
        self.social_calc = social_calc
        self.constraint = constraint
        self.bounds = bounds
    
    def optimize(self, inp: CalcRequest) -> dict:
        """Многокритериальная оптимизация SLSQP."""
        pass
```

#### 4.3. Добавить валидацию
```python
def validate_optimization_input(inp: CalcRequest) -> None:
    """Валидация входных данных перед оптимизацией."""
    if inp.site.area_ga <= 0:
        raise ValueError("site.area_ga must be > 0")
    if inp.mix.residential_share + inp.mix.commercial_share + inp.mix.social_share != 1.0:
        raise ValueError("Shares must sum to 1.0")
    # ... остальные проверки
```

#### 4.4. Заменить print на logging
```python
import logging

logger = logging.getLogger(__name__)

# Вместо print(f"DEBUG: social_effect error: {e}")
logger.error(f"Social effect calculation failed", exc_info=True)
```

#### 4.5. Улучшить обработку ошибок
```python
class OptimizationError(Exception):
    """Ошибка оптимизации проекта."""
    pass

def social_effect(x: np.ndarray) -> float:
    try:
        # расчеты
    except ValueError as e:
        raise OptimizationError(f"Invalid parameters: {e}") from e
    except Exception as e:
        raise OptimizationError(f"Calculation failed: {e}") from e
```

### 5. Написать тесты
Создать `backend/tests/test_optimizer.py`:
```python
def test_social_effect_calculation():
    """Тест расчета социального эффекта."""
    pass

def test_financial_constraint_valid():
    """Тест финансового ограничения для валидных данных."""
    pass

def test_optimize_project_success():
    """Тест успешной оптимизации."""
    pass

def test_optimize_project_invalid_input():
    """Тест с невалидными входными данными."""
    pass

def test_optimize_project_no_solution():
    """Тест когда оптимизация не находит решение."""
    pass
```

### 6. Обновить API endpoints
Файл: `backend/api/routes_finance.py`
- Заменить импорт на новый модуль оптимизации
- Добавить обработку `OptimizationError`
- Добавить валидацию запроса

### 7. Документация
Создать `backend/docs/OPTIMIZATION_ALGORITHM.md`:
- Описание целевой функции F_soc
- Формулы расчета социального эффекта
- Описание ограничений
- Описание алгоритма SLSQP
- Примеры использования

## Output

После выполнения отчёт должен быть сохранён исполнителем в:
`agents/executor/REPORTS/report_20251118_engine_refactoring.md`

Отчёт должен содержать:
- Список удаленных файлов
- Список обновленных импортов
- Результаты прогонки тестов
- Список созданных модулей
- Результаты проверки lint/mypy

---

**ПЛАН ГОТОВ. Скопируй в Coder Agent.**



