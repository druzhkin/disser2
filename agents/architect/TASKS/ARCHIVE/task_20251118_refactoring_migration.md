# Задача: Рефакторинг после миграции — Устранение дублирования кода

**Дата:** 2025-11-18  
**Приоритет:** КРИТИЧНЫЙ  
**Статус:** NEW

---

## Проблема

После миграции проекта обнаружены критические архитектурные проблемы:

### 1. Дублирование кода финмодели
- `disser/app/finance/` — старая реализация
- `disser/backend/modules/finance/` — новая реализация
- Два независимых расчётных движка

### 2. Кросс-зависимости (15 файлов)
```
backend/modules/optimizer/model_runner.py  → app.finance.*
backend/api/routes_optimizer.py            → app.finance.infra_optimizer
backend/modules/optimizer/*.py             → app.finance.schema.CalcRequest
backend/tests/*.py                         → app.* (множественные)
```

### 3. Дублирование схем данных
- `app.finance.schema.CalcRequest` — используется в optimizer
- `backend.models.finance.ProjectData` — используется в API
- `backend.models.finance_inputs.FinanceInput` — используется в engine

### 4. Neo4j интеграция не подключена
- Инфраструктура создана: `ontology_config.py`, `neo4j_loader.py`, `cypher_queries.py`
- API `routes_ontology.py` использует старый `ontology_service`
- Мок-режим везде

---

## Задачи исполнителю

### Задача 1: Анализ зависимостей `app.*` → `backend.*`

**Файл:** `agents/executor/REPORTS/report_20251118_dependencies_audit.md`

**Действия:**
1. Построить граф зависимостей между `app/` и `backend/`
2. Составить таблицу импортов:
   - Какой файл backend импортирует что из app
   - Какие функции/классы используются
   - Есть ли аналог в backend
3. Определить файлы app, которые НЕ имеют дублей в backend
4. Выявить циклические зависимости (если есть)

**Ограничения:**
- Не редактировать код
- Только анализ и отчёт

---

### Задача 2: Миграция схемы `CalcRequest`

**Файл:** `backend/models/calc_request.py` (создать)

**Цель:** Перенести `app.finance.schema.CalcRequest` в `backend.models`

**Действия:**
1. Создать `backend/models/calc_request.py`:
   - Скопировать классы: `Site`, `Mix`, `Price`, `Cost`, `Calendar`, `Finance`, `CalcRequest`
   - Заменить `from app.core.errors` на `backend.core.exceptions`
   - Добавить docstrings
2. Обновить `backend/models/__init__.py`:
   ```python
   from .calc_request import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
   ```
3. НЕ удалять `app/finance/schema.py` (пока)

**Проверка:**
```bash
python -c "from backend.models import CalcRequest; print(CalcRequest.__name__)"
```

---

### Задача 3: Рефакторинг импортов в `backend/modules/optimizer/`

**Цель:** Заменить `app.finance.*` → `backend.*`

**Файлы (4 шт):**
1. `backend/modules/optimizer/model_runner.py`
2. `backend/modules/optimizer/optimizer.py`
3. `backend/modules/optimizer/validation.py`
4. `backend/modules/optimizer/constraints.py`

**Действия для каждого:**
```python
# Старый импорт
from app.finance.schema import CalcRequest
from app.finance.areas import compute_areas
from app.finance.metrics import npv, irr

# Новый импорт
from backend.models.calc_request import CalcRequest
from backend.modules.finance.engine import calculate_geometry  # вместо compute_areas
from backend.modules.finance.metrics import calc_npv as npv, calc_irr as irr
```

**Важно:**
- Проверить сигнатуры функций (могут отличаться)
- Если функции нет в backend — скопировать из app
- Обновить вызовы, если изменились параметры

**Проверка:**
```bash
cd disser
python -m pytest backend/tests/test_optimizer.py -v
```

---

### Задача 4: Миграция недостающих модулей из `app/`

**Цель:** Перенести модули, которые используются backend, но не имеют аналогов

**Модули для переноса:**

#### 4.1 `app/finance/areas.py` → `backend/modules/finance/areas.py`
- Функция `compute_areas(inp: CalcRequest) -> Dict`
- Обновить импорты

#### 4.2 `app/finance/revenue.py` → `backend/modules/finance/revenue.py`
- Функция `revenue_stream(inp, areas)`

#### 4.3 `app/finance/costs.py` → `backend/modules/finance/costs.py`
- Функции: `capex_stream`, `opex_stream`, `tax_stream`

#### 4.4 `app/finance/cashflow.py` → `backend/modules/finance/cashflow.py`
- Функция `fcf_stream(revenue, capex, opex, tax)`

#### 4.5 `app/finance/profiles.py` → `backend/modules/finance/profiles.py`
- Функция `build_profile()`

#### 4.6 `app/analysis/ahp.py` → `backend/modules/ahp/ahp_core.py`
- Функции: `normalize_weights`, `site_score`

#### 4.7 `app/analysis/site_eval.py` → `backend/modules/ahp/site_evaluator.py`
- Функция `evaluate_site()`

#### 4.8 `app/geo/analyzer.py` → `backend/modules/geo/analyzer.py`
- Функции: `haversine_m`, `find_objects_within_radius`, `deficit_score`

#### 4.9 `app/finance/infra_optimizer.py` → `backend/modules/optimizer/infra_optimizer.py`
- Функция `optimize_infrastructure()`

**Для каждого модуля:**
1. Создать файл в backend с аналогичной структурой
2. Скопировать код, обновить импорты
3. Добавить type hints (если отсутствуют)
4. Обновить `backend/modules/*/__init__.py`
5. Написать unit-тест (минимум 1)

---

### Задача 5: Рефакторинг тестов

**Файлы (6 шт):**
1. `backend/tests/test_ahp.py`
2. `backend/tests/test_optimizer.py`
3. `backend/tests/test_financial_model.py`
4. `backend/tests/test_ahp_and_site_index.py`
5. `backend/tests/test_infra_optimizer.py`
6. `backend/tests/test_geo.py`

**Действия:**
```python
# Заменить все импорты
from app.finance.schema import CalcRequest
# ↓
from backend.models.calc_request import CalcRequest

from app.analysis.ahp import normalize_weights
# ↓
from backend.modules.ahp.ahp_core import normalize_weights
```

**Проверка:**
```bash
cd disser
python -m pytest backend/tests/ -v --tb=short
```

---

### Задача 6: Объединение дублей `finance_engine.py`

**Проблема:** Два файла с похожей логикой:
- `backend/core/finance_engine.py`
- `backend/modules/finance/engine.py`

**Цель:** Оставить один, удалить другой

**Действия:**
1. Сравнить функции в обоих файлах:
   ```bash
   grep "^def " backend/core/finance_engine.py
   grep "^def " backend/modules/finance/engine.py
   ```
2. Определить, какой файл актуальнее (смотреть на imports в API)
3. Перенести уникальные функции в `backend/modules/finance/engine.py`
4. Обновить импорты в `backend/api/routes_finance.py`
5. Удалить `backend/core/finance_engine.py`

**Проверка:**
```bash
grep -r "from backend.core.finance_engine" disser/backend/
# Должно быть 0 результатов
```

---

### Задача 7: Интеграция Neo4j с AHP API

**Цель:** Подключить `neo4j_loader` к `routes_ahp.py`

**Файлы:**
- `backend/api/routes_ahp.py` (изменить)
- `backend/modules/ahp/service.py` (создать)

**Действия:**

#### 7.1 Создать `backend/modules/ahp/service.py`:
```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader
from backend.core.config import Neo4jConfig

class AHPService:
    def __init__(self):
        self.loader = Neo4jOntologyLoader(
            mock=not Neo4jConfig.ENABLED,
            uri=Neo4jConfig.URI if Neo4jConfig.ENABLED else None
        )
    
    def get_criteria_hierarchy(self) -> Dict:
        """Получить иерархию критериев из Neo4j"""
        self.loader.load_ahp_hierarchy()
        return self.loader.get_all_criteria()
    
    def get_category_weights(self) -> Dict[str, float]:
        """Получить веса категорий"""
        categories = ["Financial", "Infrastructure", "Social", "Environmental"]
        return {cat: self.loader.get_category_weight(cat) for cat in categories}

ahp_service = AHPService()
```

#### 7.2 Обновить `backend/api/routes_ahp.py`:
```python
from backend.modules.ahp.service import ahp_service

@router.get("/ahp/criteria")
def get_ahp_criteria():
    """Получить иерархию критериев МАИ"""
    return ahp_service.get_criteria_hierarchy()

@router.get("/ahp/weights")
def get_category_weights():
    """Получить веса категорий"""
    return ahp_service.get_category_weights()
```

**Проверка:**
```bash
curl http://localhost:8000/api/ahp/criteria
curl http://localhost:8000/api/ahp/weights
```

---

### Задача 8: Финальная проверка

**Действия:**
1. Lint-проверка:
   ```bash
   cd disser
   ruff check backend/ --fix
   black backend/ --check
   ```

2. Type-проверка:
   ```bash
   mypy backend/ --config-file=mypy.ini
   ```

3. Тесты:
   ```bash
   pytest backend/tests/ -v --cov=backend --cov-report=term-missing
   ```

4. Проверка импортов app.*:
   ```bash
   grep -r "from app\." disser/backend/ || echo "✅ Нет импортов app.*"
   ```

5. API health check:
   ```bash
   cd disser/backend
   uvicorn main:app --host 0.0.0.0 --port 8000 &
   sleep 2
   curl http://localhost:8000/health
   curl http://localhost:8000/api/health
   ```

---

## Критерии приёмки

| № | Критерий | Проверка |
|---|----------|----------|
| 1 | Нет импортов `from app.*` в `backend/` | `grep -r "from app\." backend/` = 0 |
| 2 | Все тесты проходят | `pytest backend/tests/ -v` = PASSED |
| 3 | Нет lint ошибок | `ruff check backend/` = 0 errors |
| 4 | Нет type errors | `mypy backend/` = Success |
| 5 | API запускается | `curl /health` = 200 OK |
| 6 | Neo4j интегрирован с AHP | `curl /api/ahp/criteria` = JSON |
| 7 | Дублей finance_engine нет | Только 1 файл |

---

## Риски

1. **Изменение сигнатур функций** → unit-тесты обязательны
2. **Циклические импорты** → проверять граф зависимостей
3. **Сломанные тесты** → фиксировать сразу после каждой задачи
4. **Neo4j не установлен** → мок-режим должен работать

---

## Порядок выполнения

```
Задача 1 (анализ)
  ↓
Задача 2 (CalcRequest)
  ↓
Задача 4 (миграция модулей app → backend)
  ↓
Задача 3 (рефакторинг optimizer)
  ↓
Задача 5 (рефакторинг тестов)
  ↓
Задача 6 (объединение engine)
  ↓
Задача 7 (Neo4j + AHP)
  ↓
Задача 8 (финальная проверка)
```

---

## Время выполнения

- Задача 1: 30 мин
- Задача 2: 20 мин
- Задача 3: 40 мин
- Задача 4: 2-3 часа (9 модулей)
- Задача 5: 1 час
- Задача 6: 30 мин
- Задача 7: 1 час
- Задача 8: 30 мин

**Итого:** ~6-7 часов

---

## После выполнения

1. Создать отчёт `agents/executor/REPORTS/report_20251118_refactoring_complete.md`
2. Обновить `agents/memory/PROJECT_MEMORY.md`
3. Пометить `disser/app/` как DEPRECATED (добавить README)
4. Создать PR с описанием изменений



