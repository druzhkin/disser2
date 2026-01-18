# Architectural Report 006 — Technical Debt Analysis & Refactoring Roadmap

**Дата:** 2025-11-18  
**Архитектор:** AI Assistant  
**Статус:** ✅ АНАЛИЗ ЗАВЕРШЁН

---

## Executive Summary

### Текущая ситуация

Проект находится на **критической развилке**:
- ✅ Backend функционирует (API работает, 5/6 smoke tests pass)
- ❌ **19 тестов не собираются** из-за несогласованности импортов
- ⚠️ Две параллельные архитектуры: `app/finance/` vs `backend/modules/finance/`
- ⚠️ 6 ошибок типизации (mypy)

**Ключевая проблема:** Проект мигрирует с одной архитектуры на другую, но миграция **не завершена**.

### Принятые архитектурные решения

1. **Единая структура:** Миграция на `backend/*` как основную
2. **Абсолютные импорты:** Все импорты через `backend.modules.*`
3. **Поэтапная типизация:** Начать с критичных модулей
4. **Roadmap:** 3 спринта до production-ready

---

## 1. Анализ структуры импортов

### Проблема: Дублирование архитектуры

**Текущее состояние:**

```
disser/
├── app/                          # СТАРАЯ архитектура (Pydantic models)
│   └── finance/
│       ├── schema.py             # CalcRequest, Site, Mix, etc.
│       ├── areas.py
│       ├── metrics.py
│       └── profiles.py
│
└── backend/                      # НОВАЯ архитектура (FastAPI)
    ├── modules/
    │   ├── finance/
    │   │   ├── engine.py
    │   │   ├── metrics.py        # ДУБЛИКАТ
    │   │   └── financing.py
    │   └── optimizer/
    └── tests/
        └── test_financial_model.py
            # Импортирует из ОБЕИХ архитектур!
            from app.finance.schema import CalcRequest
            from backend.modules.optimizer.model_runner import run_model
```

**Анализ проблемы:**

| Файл теста | Импорт из `app/` | Импорт из `backend/` | Проблема |
|------------|------------------|----------------------|----------|
| `test_financial_model.py` | `app.finance.schema` | `backend.modules.optimizer` | ✅ Собирается |
| `test_optimizer.py` | `app.finance.schema` | `backend.modules.optimizer` | ✅ Собирается |
| `test_dissertation_compliance.py` | `app.finance.*` (4 модуля) | `backend.modules.optimizer` | ✅ Собирается |
| `test_tep_calc.py` | — | `modules.tep` (ОТНОСИТЕЛЬНЫЙ) | ❌ ModuleNotFoundError |
| `test_optimization_social_focus.py` | — | `modules.finance.facade` | ❌ ModuleNotFoundError |

**Вывод:** Тесты работают с гибридной схемой:
- **Pydantic models** → `app.finance.schema`
- **Бизнес-логика** → `backend.modules.*`

Но часть тестов использует **относительные импорты** (`modules.*` вместо `backend.modules.*`), что ломает pytest.

---

### Архитектурное решение: Единая структура

**Решение ADR-001: Полная миграция на `backend/`**

**Обоснование:**
1. `backend/` — более современная структура (FastAPI + модульность)
2. `app/` содержит только schema и утилиты (дубликаты)
3. Миграция уже начата, нужно завершить

**План миграции:**

```
ФАЗА 1: Консолидация моделей
  app/finance/schema.py → backend/models/finance.py
  
ФАЗА 2: Консолидация утилит
  app/finance/areas.py → backend/modules/finance/areas.py (УЖЕ ЕСТЬ дубликат)
  app/finance/metrics.py → backend/modules/finance/metrics.py (УЖЕ ЕСТЬ)
  app/finance/profiles.py → backend/modules/finance/profiles.py (УЖЕ ЕСТЬ)
  
ФАЗА 3: Удаление app/
  Удалить всю папку app/ после переноса
  
ФАЗА 4: Обновление импортов
  Все тесты: from backend.models.finance import CalcRequest
  Все API: from backend.models.finance import CalcRequest
```

**Целевая структура:**

```
disser/
└── backend/
    ├── models/
    │   ├── finance.py        # CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
    │   ├── ahp.py
    │   └── ontology.py
    ├── modules/
    │   ├── finance/
    │   │   ├── engine.py
    │   │   ├── areas.py
    │   │   ├── metrics.py
    │   │   └── financing.py
    │   └── optimizer/
    ├── api/
    │   └── routes_finance.py
    └── tests/
        └── test_financial_model.py
            # ТОЛЬКО абсолютные импорты:
            from backend.models.finance import CalcRequest
            from backend.modules.optimizer.model_runner import run_model
```

---

### ADR-002: Абсолютные импорты

**Решение:** Использовать только абсолютные импорты во всех файлах.

**Обоснование:**
- ✅ Явность: сразу видно откуда модуль
- ✅ Pytest работает без манипуляций с `sys.path`
- ✅ IDE автодополнение работает корректно
- ❌ Длиннее писать (минус незначителен)

**Правила:**

```python
# ✅ ПРАВИЛЬНО (абсолютные)
from backend.models.finance import CalcRequest
from backend.modules.finance.engine import run_full_model
from backend.modules.optimizer.model_runner import run_model

# ❌ НЕПРАВИЛЬНО (относительные в tests)
from modules.finance.facade import optimize_project
from ..models.finance import CalcRequest

# ⚠️ ДОПУСТИМО (относительные внутри модуля)
# Внутри backend/modules/finance/engine.py:
from .metrics import npv, irr
from .areas import compute_areas
```

**Исключения:** Относительные импорты допускаются **только внутри одного модуля**.

---

### ADR-003: Структура пакетов

**Решение:** `backend` — корневой пакет проекта.

**Обязательные `__init__.py`:**

```
backend/
├── __init__.py                  # Пустой
├── models/
│   └── __init__.py              # Экспорты для удобства
├── modules/
│   ├── __init__.py              # Пустой
│   ├── finance/
│   │   └── __init__.py          # Экспорты функций
│   └── optimizer/
│       └── __init__.py          # Экспорты
├── api/
│   └── __init__.py
└── tests/
    └── __init__.py              # Пустой
```

**Пример `backend/models/__init__.py`:**

```python
"""Models package - Pydantic schemas for API."""

from .finance import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
from .ahp import AHPRequest, AHPResult
from .ontology import OntologyGraph

__all__ = [
    "CalcRequest", "Site", "Mix", "Price", "Cost", "Calendar", "Finance",
    "AHPRequest", "AHPResult",
    "OntologyGraph",
]
```

**Пример `backend/modules/finance/__init__.py`:**

```python
"""Finance module - Financial modeling engine."""

from .engine import run_full_model, load_input_data, export_model
from .metrics import npv, irr, roi, payback
from .areas import compute_areas

# Алиасы для обратной совместимости
run_financial_model = run_full_model

__all__ = [
    "run_full_model",
    "run_financial_model",  # алиас
    "load_input_data",
    "export_model",
    "npv", "irr", "roi", "payback",
    "compute_areas",
]
```

---

## 2. Оценка приоритетов рефакторинга

### Матрица приоритетов

| # | Проблема | Критичность | Сложность | Риск | Приоритет |
|---|----------|-------------|-----------|------|-----------|
| **P0** | **Import errors (19 тестов)** | 🔴 HIGH | 🟡 MEDIUM | LOW | **1** |
| **P0** | **Missing `requests` in requirements** | 🔴 HIGH | 🟢 LOW | NONE | **2** |
| **P0** | **Syntax errors (3 теста)** | 🟡 MEDIUM | 🟢 LOW | NONE | **3** |
| **P1** | **Type annotations (6 ошибок mypy)** | 🟡 MEDIUM | 🟡 MEDIUM | LOW | **4** |
| **P1** | **Консолидация app/ → backend/** | 🟡 MEDIUM | 🔴 HIGH | HIGH | **5** |
| **P2** | **Test coverage < 80%** | 🟢 LOW | 🔴 HIGH | LOW | **6** |
| **P2** | **Pre-commit hooks** | 🟢 LOW | 🟡 MEDIUM | NONE | **7** |
| **P2** | **CI/CD pipeline** | 🟢 LOW | 🟡 MEDIUM | NONE | **8** |

### Оценка времени (Story Points)

**Story Point = 2 часа работы**

| Задача | Story Points | Описание |
|--------|--------------|----------|
| Исправить import errors | **3 SP** (6 часов) | Переписать 19 тестов на абсолютные импорты |
| Добавить `requests` | **0.5 SP** (1 час) | Одна строка в requirements.txt + установка |
| Исправить syntax errors | **1 SP** (2 часа) | Найти и исправить 3 ошибки |
| Исправить mypy errors | **2 SP** (4 часа) | Добавить type hints в 6 местах |
| Консолидация app/ → backend/ | **8 SP** (16 часов) | Миграция schema, обновление всех импортов |
| Увеличить coverage до 80% | **10 SP** (20 часов) | Написать недостающие тесты |
| Pre-commit hooks | **2 SP** (4 часа) | Настроить black, ruff, mypy |
| CI/CD pipeline | **3 SP** (6 часов) | GitHub Actions workflow |

**Итого Спринт 1 (P0):** 4.5 SP = **9 часов**  
**Итого Спринт 2 (P1):** 10 SP = **20 часов**  
**Итого Спринт 3 (P2):** 15 SP = **30 часов**

---

## 3. Архитектурные решения

### ADR-004: Стратегия типизации

**Решение:** Поэтапная типизация (Gradual Typing)

**Обоснование:**
- ✅ Не блокирует разработку
- ✅ Начинаем с критичных модулей
- ✅ Со временем достигнем 100% coverage
- ❌ Временно разный уровень типизации в коде

**План типизации:**

**Фаза 1 (Спринт 2): Критичные модули (60% coverage)**
- ✅ `backend/models/` — уже типизированы (Pydantic)
- 🔧 `backend/modules/finance/engine.py`
- 🔧 `backend/modules/finance/metrics.py`
- 🔧 `backend/modules/optimizer/optimizer.py`

**Фаза 2 (Спринт 3): Расширенные модули (80% coverage)**
- 🔧 `backend/api/routes_*.py`
- 🔧 `backend/modules/ahp/`
- 🔧 `backend/tools/validator.py`

**Фаза 3 (После релиза): 100% coverage**
- 🔧 `backend/core/`
- 🔧 Все оставшиеся модули

**Правила типизации:**

```python
# ✅ ОБЯЗАТЕЛЬНО: Public API
def run_full_model(input_data: Dict[str, Any]) -> Dict[str, Any]:
    ...

# ✅ ОБЯЗАТЕЛЬНО: Параметры функций
def calculate_npv(cashflows: List[float], discount_rate: float) -> float:
    ...

# ⚠️ ЖЕЛАТЕЛЬНО: Внутренние переменные
result: Dict[str, float] = {"npv": 0.0, "irr": 0.0}

# ❌ НЕ НУЖНО: Очевидные типы
x = 10  # int очевиден
s = "hello"  # str очевиден
```

**Mypy конфигурация:**

```ini
# mypy.ini
[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = False  # Пока False, потом True
ignore_missing_imports = True

[mypy-backend.modules.finance.*]
disallow_untyped_defs = True  # Строго для finance

[mypy-backend.modules.optimizer.*]
disallow_untyped_defs = True  # Строго для optimizer
```

---

### ADR-005: Стратегия тестирования

**Решение:** Пирамида тестирования с фокусом на unit-тесты

```
        /\
       /E2E\      ← 5% (Playwright: основной flow)
      /------\
     /  API   \   ← 15% (FastAPI TestClient)
    /----------\
   / Unit Tests \ ← 80% (Pytest: все модули)
  /--------------\
```

**Цели покрытия:**

| Модуль | Текущее | Цель Спринт 2 | Цель Спринт 3 |
|--------|---------|---------------|---------------|
| `backend/models/` | ~80% | 90% | 95% |
| `backend/modules/finance/` | ~40% | 70% | 90% |
| `backend/modules/optimizer/` | ~30% | 70% | 85% |
| `backend/api/` | ~50% | 70% | 80% |
| `backend/core/` | ~20% | 50% | 70% |
| **ОБЩЕЕ** | **~40%** | **70%** | **85%** |

**Приоритеты тестирования:**

**Спринт 2: Критичные модули**
1. ✅ `test_finance.py` — финансовые расчеты
2. ✅ `test_optimizer.py` — оптимизация
3. 🔧 `test_areas.py` — расчет площадей
4. 🔧 `test_cashflow.py` — денежные потоки

**Спринт 3: Расширенное покрытие**
5. 🔧 `test_api_routes.py` — все API endpoints
6. 🔧 `test_validator.py` — валидация Excel
7. 🔧 `test_ahp.py` — метод анализа иерархий

**Smoke tests (обязательные):**

```python
# backend/tests/test_smoke.py
def test_backend_starts():
    """Backend запускается без ошибок."""
    from backend.main import app
    assert app is not None

def test_health_endpoint():
    """Health endpoint отвечает."""
    response = client.get("/api/health")
    assert response.status_code == 200

def test_finance_calc_basic():
    """Базовый расчет работает."""
    response = client.post("/api/finance/calc", json=minimal_payload)
    assert response.status_code == 200
    assert "kpi" in response.json()
```

---

### ADR-006: Shared модули и утилиты

**Решение:** Централизовать общие утилиты в `backend/core/`

**Структура:**

```
backend/core/
├── __init__.py
├── config.py           # Конфигурация (env vars)
├── logger.py           # Loguru logger
├── norms.py            # Нормативы (ТЭП)
├── errors.py           # Кастомные исключения
└── utils.py            # Общие утилиты
```

**Правила:**
- ❌ НЕ смешивать бизнес-логику и утилиты
- ✅ Утилиты должны быть **stateless** (без side effects)
- ✅ Один файл — одна ответственность

**Пример `backend/core/utils.py`:**

```python
"""Общие утилиты проекта."""

from typing import Dict, Any
import json
from pathlib import Path

def load_json(path: Path) -> Dict[str, Any]:
    """Загрузить JSON файл."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data: Dict[str, Any], path: Path) -> None:
    """Сохранить данные в JSON."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    """Нормализовать веса (сумма = 1.0)."""
    total = sum(weights.values())
    return {k: v / total for k, v in weights.items()}
```

---

## 4. Roadmap на 3 спринта

### Спринт 1: "Стабилизация" (Неделя 1-2)

**Цель:** Исправить критичные проблемы, запустить все тесты

**Задачи:**

| # | Задача | SP | Исполнитель | Статус |
|---|--------|----|-----------|----|
| 1.1 | Добавить `requests` в requirements.txt | 0.5 | Executor | ⏳ |
| 1.2 | Исправить 3 syntax errors в тестах | 1 | Executor | ⏳ |
| 1.3 | Переписать 19 тестов на абсолютные импорты | 3 | Executor | ⏳ |
| 1.4 | Создать `backend/models/finance.py` (schema) | 1 | Executor | ⏳ |
| 1.5 | Обновить `backend/models/__init__.py` | 0.5 | Executor | ⏳ |
| 1.6 | Запустить полный test suite (71+ тест) | 0.5 | Executor | ⏳ |
| 1.7 | Документировать решения по импортам (ADR) | 1 | Architect | ⏳ |

**Итого:** 7.5 SP = **15 часов**

**Критерии успеха:**
- ✅ Все 71 теста собираются без ошибок
- ✅ Pytest проходит (может быть fails, но не errors)
- ✅ Smoke tests: 6/6 PASS
- ✅ Документ `ARCHITECTURE_DECISIONS.md` создан

**Блокеры:** Нет

---

### Спринт 2: "Типизация и качество" (Неделя 3-4)

**Цель:** Улучшить качество кода, увеличить покрытие

**Задачи:**

| # | Задача | SP | Исполнитель | Статус |
|---|--------|----|-----------|----|
| 2.1 | Исправить 6 mypy errors | 2 | Executor | ⏳ |
| 2.2 | Добавить type hints в `engine.py` | 2 | Executor | ⏳ |
| 2.3 | Добавить type hints в `metrics.py` | 1 | Executor | ⏳ |
| 2.4 | Создать `mypy.ini` конфигурацию | 0.5 | Executor | ⏳ |
| 2.5 | Написать тесты для `areas.py` | 1 | Executor | ⏳ |
| 2.6 | Написать тесты для `cashflow.py` | 1 | Executor | ⏳ |
| 2.7 | Настроить pre-commit hooks (black, ruff) | 2 | Executor | ⏳ |
| 2.8 | Увеличить coverage до 70% | 3 | Executor | ⏳ |

**Итого:** 12.5 SP = **25 часов**

**Критерии успеха:**
- ✅ Mypy проходит без ошибок (warnings допустимы)
- ✅ Coverage >= 70% (pytest-cov)
- ✅ Pre-commit hooks установлены
- ✅ Код проходит black + ruff без предупреждений

**Блокеры:** Спринт 1 должен быть завершён

---

### Спринт 3: "Production Ready" (Неделя 5-6)

**Цель:** Подготовить к защите диссертации

**Задачи:**

| # | Задача | SP | Исполнитель | Статус |
|---|--------|----|-----------|----|
| 3.1 | Консолидировать `app/` → `backend/models/` | 8 | Executor | ⏳ |
| 3.2 | Обновить все импорты в проекте | 2 | Executor | ⏳ |
| 3.3 | Удалить папку `app/` | 0.5 | Executor | ⏳ |
| 3.4 | Настроить GitHub Actions (CI/CD) | 3 | Executor | ⏳ |
| 3.5 | Документировать API (Swagger/OpenAPI) | 2 | Architect | ⏳ |
| 3.6 | Создать архитектурные диаграммы (mermaid) | 2 | Architect | ⏳ |
| 3.7 | Написать README.md | 1 | Architect | ⏳ |
| 3.8 | Увеличить coverage до 85% | 5 | Executor | ⏳ |

**Итого:** 23.5 SP = **47 часов**

**Критерии успеха:**
- ✅ Одна архитектура (`backend/`), нет `app/`
- ✅ CI/CD pipeline работает (pytest + mypy + coverage)
- ✅ Coverage >= 85%
- ✅ Документация полная (API + архитектура)
- ✅ Проект готов к защите диссертации

**Блокеры:** Спринт 2 должен быть завершён

---

## 5. Анализ рисков

### Технические риски

| Риск | Вероятность | Влияние | Митигация | Contingency |
|------|-------------|---------|-----------|-------------|
| **Breaking changes при миграции `app/` → `backend/`** | 🔴 HIGH | 🔴 HIGH | Пошаговая миграция, тесты после каждого шага | Откат через git, временный алиас импортов |
| **Конфликты зависимостей** | 🟡 MEDIUM | 🟡 MEDIUM | Virtual environment, `requirements.txt` lock | Использовать `poetry` или `pip-tools` |
| **Падение производительности после типизации** | 🟢 LOW | 🟡 MEDIUM | Benchmarking до/после | Отключить mypy strict mode |
| **Нехватка времени на 85% coverage** | 🔴 HIGH | 🟡 MEDIUM | Приоритизация критичных модулей | Снизить цель до 75% |
| **Ломается frontend после изменения API** | 🟡 MEDIUM | 🔴 HIGH | API contracts фиксированы, тесты E2E | Версионирование API (`/api/v1/`) |

### Организационные риски

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| **Архитектор недоступен** | 🟢 LOW | 🟡 MEDIUM | Детальные ADR документы |
| **Исполнитель перегружен** | 🟡 MEDIUM | 🟡 MEDIUM | Перераспределение задач между спринтами |
| **Задержка в Спринте 1** | 🟡 MEDIUM | 🔴 HIGH | Начать Спринт 2 параллельно (типизация) |

### Зависимости между задачами

```mermaid
graph TD
    A[1.3: Исправить import errors] --> B[1.6: Запустить все тесты]
    A --> C[2.1: Исправить mypy errors]
    B --> D[2.8: Увеличить coverage до 70%]
    C --> E[2.4: Настроить mypy.ini]
    E --> F[3.4: CI/CD pipeline]
    D --> G[3.8: Увеличить coverage до 85%]
    
    H[3.1: Консолидация app/] --> I[3.2: Обновить импорты]
    I --> J[3.3: Удалить app/]
    J --> B
    
    style A fill:#ff9999
    style H fill:#ff9999
    style F fill:#99ff99
```

**Критический путь:** 1.3 → 1.6 → 2.8 → 3.8 (Тесты и покрытие)

---

## 6. Метрики успеха

### Целевые метрики

| Метрика | Базовая линия | Спринт 1 | Спринт 2 | Спринт 3 |
|---------|---------------|----------|----------|----------|
| **Тесты без ошибок сборки** | 52/71 (73%) | 71/71 (100%) | 71/71 | 80+/80+ |
| **Mypy errors** | 6 | 6 | 0 | 0 |
| **Test coverage** | ~40% | ~50% | ~70% | ~85% |
| **Type coverage** | ~20% | ~20% | ~60% | ~80% |
| **Smoke tests PASS** | 5/6 (83%) | 6/6 (100%) | 6/6 | 6/6 |
| **Import structure** | Hybrid | Hybrid | Pure `backend/` | Pure `backend/` |
| **CI/CD status** | ❌ None | ❌ None | ⚠️ Local only | ✅ GitHub Actions |

### Метрики качества кода

| Метрика | Инструмент | Цель Спринт 3 |
|---------|-----------|---------------|
| **Code style** | black, ruff | 100% соответствие |
| **Cyclomatic complexity** | radon | < 10 для критичных функций |
| **Duplicated code** | pylint | < 5% |
| **Documentation coverage** | interrogate | > 80% для public API |

### Dashboard отслеживания

**Еженедельный отчёт:**

```markdown
## Спринт X — Неделя Y

### Метрики
- Tests passing: 65/71 (92%)
- Coverage: 58% → **Цель: 70%**
- Mypy errors: 3 → **Цель: 0**
- Story points completed: 8/12.5 (64%)

### Риски
- ⚠️ Отставание от графика на 1 день

### Блокеры
- Нет

### Следующая неделя
- Завершить задачу 2.8 (coverage)
- Начать задачу 3.1 (консолидация)
```

---

## 7. Детальные задачи для Исполнителя (Спринт 1)

### Task 007: Добавить `requests` в requirements

**Файл:** `disser/backend/requirements.txt`

**Проблема:** Тесты импортируют `requests`, но пакет не в зависимостях.

**Решение:**
1. Открыть `backend/requirements.txt`
2. Добавить строку:
   ```
   requests==2.31.0
   ```
3. Установить: `pip install requests==2.31.0`
4. Проверить: `python -c "import requests; print(requests.__version__)"`

**Критерий приёмки:** `import requests` работает без ошибок.

**Оценка:** 0.5 SP (1 час)

---

### Task 008: Исправить syntax errors в тестах

**Файлы:** 
- `backend/tests/test_X.py` (найти через pytest)

**Проблема:** 3 теста имеют синтаксические ошибки.

**Решение:**
1. Запустить: `python -m pytest backend/tests/ --collect-only`
2. Найти файлы с ошибками (syntax error)
3. Открыть каждый файл
4. Исправить синтаксис (вероятно, незакрытые скобки или неправильные отступы)
5. Проверить: `python -m py_compile <файл>`

**Критерий приёмки:** Все тесты собираются без syntax errors.

**Оценка:** 1 SP (2 часа)

---

### Task 009: Переписать тесты на абсолютные импорты

**Файлы:**
- `backend/tests/test_tep_calc.py`
- `backend/tests/test_optimization_social_focus.py`
- Все тесты с относительными импортами (`from modules...`)

**Проблема:** 19 тестов используют относительные импорты, что ломает pytest.

**Решение:**
1. Найти все файлы с `from modules.`:
   ```bash
   grep -r "from modules\." backend/tests/
   ```
2. Для каждого файла:
   ```python
   # БЫЛО:
   from modules.finance.facade import optimize_project
   
   # СТАЛО:
   from backend.modules.finance.facade import optimize_project
   ```
3. Проверить каждый файл:
   ```bash
   python -m pytest backend/tests/test_X.py::TestClass --collect-only
   ```

**Критерий приёмки:** Все тесты собираются, 0 ModuleNotFoundError.

**Оценка:** 3 SP (6 часов)

---

### Task 010: Создать `backend/models/finance.py`

**Файл:** `backend/models/finance.py` (новый)

**Проблема:** Schema разбросаны в `app/finance/schema.py`, нужна консолидация.

**Решение:**
1. Скопировать содержимое `app/finance/schema.py` → `backend/models/finance.py`
2. Обновить импорты внутри файла (если есть относительные)
3. Не удалять `app/finance/schema.py` пока (Спринт 3)
4. Создать `backend/models/__init__.py`:
   ```python
   from .finance import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
   
   __all__ = ["CalcRequest", "Site", "Mix", "Price", "Cost", "Calendar", "Finance"]
   ```

**Критерий приёмки:** 
```python
from backend.models.finance import CalcRequest  # работает
```

**Оценка:** 1 SP (2 часа)

---

### Task 011: Запустить полный test suite

**Цель:** Убедиться что все тесты собираются

**Команда:**
```bash
python -m pytest backend/tests/ -v --tb=short
```

**Ожидаемый результат:**
- ✅ 71+ tests collected
- ✅ 0 errors during collection
- ⚠️ Failures допустимы (но не errors)

**Критерий приёмки:** `pytest` завершается без ошибок сборки.

**Оценка:** 0.5 SP (1 час)

---

## 8. Выводы и рекомендации

### Ключевые выводы

1. **Проект на развилке:** Незавершённая миграция создаёт технический долг
2. **Быстрый win:** Исправление импортов разблокирует 19 тестов
3. **Критический путь:** Тесты → Типизация → Консолидация → Production
4. **Риск:** Миграция `app/` → `backend/` может сломать код

### Рекомендации Архитектора

**Немедленные действия (Спринт 1):**
- ✅ Исправить импорты в тестах (Task 009)
- ✅ Добавить `requests` (Task 007)
- ✅ Запустить все тесты (Task 011)

**Среднесрочные (Спринт 2):**
- ⚠️ Типизация может подождать до завершения Спринта 1
- ✅ Pre-commit hooks важны для дисциплины

**Долгосрочные (Спринт 3):**
- 🔴 **НЕ начинать консолидацию `app/` до завершения Спринта 2**
- ✅ CI/CD критичен для диссертации

### Альтернативная стратегия (если времени мало)

**План Б: Минимальный MVP**

Если нужно ускориться, пропустить:
- ❌ Полную консолидацию `app/` → `backend/` (оставить гибрид)
- ❌ 85% coverage (достаточно 70%)
- ❌ Строгую типизацию (оставить mypy warnings)

**Сфокусироваться на:**
- ✅ Все тесты работают (Спринт 1)
- ✅ CI/CD pipeline (Спринт 3)
- ✅ Документация API (Спринт 3)

---

## Приложения

### Приложение A: Архитектурные решения (ADR)

Создан документ `docs/ARCHITECTURE_DECISIONS.md`:

- ADR-001: Полная миграция на `backend/`
- ADR-002: Абсолютные импорты
- ADR-003: Структура пакетов
- ADR-004: Поэтапная типизация
- ADR-005: Пирамида тестирования
- ADR-006: Shared модули в `backend/core/`

### Приложение B: Roadmap

Создан документ `docs/ROADMAP.md` с детальным планом 3 спринтов.

### Приложение C: Анализ рисков

Создан документ `docs/RISKS.md` с планами митигации.

---

**Статус:** ✅ АНАЛИЗ ЗАВЕРШЁН  
**Следующий шаг:** Передать Task 007-011 Исполнителю  
**Ожидаемый срок Спринта 1:** 2 недели  

---

**ПЛАН ГОТОВ. Скопируй в Coder Agent.**



