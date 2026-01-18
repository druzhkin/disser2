# Отчёт архитектора: Анализ миграции проекта

**Дата:** 2025-11-18  
**Архитектор:** AI Architect Agent  
**Статус:** ✅ ЗАВЕРШЁН

---

## Исполнительное резюме

Проведён аудит проекта после миграции. Выявлены критические архитектурные проблемы:

- **15 файлов** в `backend/` импортируют из устаревшего `app/`
- **Дублирование финмодели** в двух местах
- **Neo4j не интегрирован** с API (только мок-режим)
- **3 схемы данных** для одной сущности (CalcRequest/ProjectData/FinanceInput)

**Риски:** Циклические зависимости, сложность поддержки, несогласованность данных.

**Решение:** Рефакторинг в 8 задач, ~6-7 часов работы.

---

## Структура проекта (текущая)

```
disser/
├── app/                          ⚠️ LEGACY CODE (используется backend)
│   ├── finance/                  ← Импортируется из backend/modules/optimizer
│   ├── analysis/                 ← Импортируется из backend/tests
│   └── geo/                      ← Импортируется из backend/tests
│
├── backend/                      ✅ АКТУАЛЬНЫЙ КОД
│   ├── api/                      
│   │   ├── routes_finance.py     → backend.modules.finance
│   │   ├── routes_optimizer.py   → app.finance.infra_optimizer ⚠️
│   │   ├── routes_ahp.py         → (старый сервис, не Neo4j) ⚠️
│   │   └── routes_ontology.py    → (старый сервис, не Neo4j) ⚠️
│   │
│   ├── modules/
│   │   ├── finance/              ← Новая реализация (дубль app/finance)
│   │   ├── optimizer/            → app.finance.* ⚠️
│   │   ├── ontology/             ✅ Neo4j готов (но не подключен)
│   │   ├── ahp/
│   │   ├── map/
│   │   └── tep/
│   │
│   ├── models/                   ← 3 схемы для финмодели ⚠️
│   │   ├── finance.py            (ProjectData)
│   │   ├── finance_inputs.py     (FinanceInput)
│   │   └── calc_request.py       ❌ НЕТ (нужно создать)
│   │
│   ├── core/
│   │   ├── config.py             ✅ Neo4jConfig готов
│   │   ├── ontology_config.py    ✅ OWL-классы готовы
│   │   └── finance_engine.py     ⚠️ Дубль modules/finance/engine.py
│   │
│   └── tests/                    → app.* ⚠️ (6 файлов)
│
└── frontend/                     ✅ React UI
```

---

## Выявленные проблемы

### 1. Кросс-зависимости `backend/ → app/`

| Файл backend | Импортирует из app | Назначение |
|--------------|-------------------|------------|
| `modules/optimizer/model_runner.py` | `app.finance.schema.CalcRequest` | Схема данных |
| `modules/optimizer/model_runner.py` | `app.finance.areas.compute_areas` | Расчёт площадей |
| `modules/optimizer/model_runner.py` | `app.finance.revenue.revenue_stream` | Доходы |
| `modules/optimizer/model_runner.py` | `app.finance.costs.*` | CAPEX/OPEX/Tax |
| `modules/optimizer/model_runner.py` | `app.finance.cashflow.fcf_stream` | Денежный поток |
| `modules/optimizer/model_runner.py` | `app.finance.metrics.*` | NPV/IRR/ROI |
| `modules/optimizer/optimizer.py` | `app.finance.schema.CalcRequest` | Схема данных |
| `modules/optimizer/validation.py` | `app.finance.schema.CalcRequest` | Валидация |
| `modules/optimizer/constraints.py` | `app.finance.schema.CalcRequest` | Ограничения |
| `api/routes_optimizer.py` | `app.finance.infra_optimizer` | API endpoint |
| `tests/test_ahp.py` | `app.analysis.ahp.*` | Тесты МАИ |
| `tests/test_optimizer.py` | `app.finance.schema.CalcRequest` | Тесты оптимизатора |
| `tests/test_financial_model.py` | `app.finance.schema.CalcRequest` | Тесты финмодели |
| `tests/test_ahp_and_site_index.py` | `app.analysis.*` | Тесты AHP+site |
| `tests/test_infra_optimizer.py` | `app.finance.infra_optimizer` | Тесты оптимизации |
| `tests/test_geo.py` | `app.geo.analyzer.*` | Тесты геоанализа |

**Итого:** 15 файлов, ~30 импортов

---

### 2. Дублирование кода финмодели

#### Реализация #1: `app/finance/`
```python
# app/finance/schema.py
class CalcRequest(BaseModel):
    site: Site
    mix: Mix
    price: Price
    cost: Cost
    calendar: Calendar
    finance: Finance
```

**Используется:**
- `backend/modules/optimizer/*` (4 файла)
- `backend/tests/*` (3 файла)

#### Реализация #2: `backend/modules/finance/`
```python
# backend/modules/finance/engine.py
def run_full_model(data: Dict) -> Dict:
    geometry = calculate_geometry(data)
    economics = calculate_economics(data, geometry)
    series = build_quarterly_series(...)
    kpis = calculate_kpis(series)
    return {...}
```

**Используется:**
- `backend/api/routes_finance.py`

#### Реализация #3: `backend/core/finance_engine.py`
```python
# backend/core/finance_engine.py
def build_cashflow_table(...) -> list:
    # Похожая логика, но другая сигнатура
    ...
```

**Статус:** Неясно, используется ли

---

### 3. Схемы данных (3 варианта для одной сущности)

| Схема | Файл | Используется |
|-------|------|--------------|
| `CalcRequest` | `app/finance/schema.py` | optimizer, tests |
| `ProjectData` | `backend/models/finance.py` | routes_finance |
| `FinanceInput` | `backend/models/finance_inputs.py` | ??? |

**Проблема:** Нет единой схемы входных данных.

---

### 4. Neo4j инфраструктура не подключена

**Создано (Sprint 1.1):**
```
✅ backend/core/ontology_config.py       (OWL-классы, иерархия МАИ)
✅ backend/modules/ontology/neo4j_loader.py  (Loader с кэшем)
✅ backend/modules/ontology/cypher_queries.py (13 запросов)
✅ backend/core/config.py                (Neo4jConfig)
✅ backend/tests/test_ahp.py             (+10 тестов)
```

**Не подключено:**
- `backend/api/routes_ahp.py` — использует старый калькулятор, не Neo4j
- `backend/api/routes_ontology.py` — использует `ontology_service` (старый)

**Статус:** Мок-режим везде (`Neo4jConfig.ENABLED = false`)

---

### 5. Модули из `app/` без аналогов в `backend/`

| Модуль app | Функции | Используется backend |
|------------|---------|---------------------|
| `app/finance/areas.py` | `compute_areas()` | optimizer/model_runner ✅ |
| `app/finance/revenue.py` | `revenue_stream()` | optimizer/model_runner ✅ |
| `app/finance/costs.py` | `capex_stream()`, `opex_stream()`, `tax_stream()` | optimizer/model_runner ✅ |
| `app/finance/cashflow.py` | `fcf_stream()` | optimizer/model_runner ✅ |
| `app/finance/profiles.py` | `build_profile()` | tests ✅ |
| `app/finance/infra_optimizer.py` | `optimize_infrastructure()` | routes_optimizer ✅ |
| `app/analysis/ahp.py` | `normalize_weights()`, `site_score()` | tests/test_ahp ✅ |
| `app/analysis/site_eval.py` | `evaluate_site()` | tests ✅ |
| `app/geo/analyzer.py` | `haversine_m()`, `find_objects_within_radius()` | tests/test_geo ✅ |

**Вывод:** Эти модули **НУЖНЫ** backend, их нужно перенести.

---

## Граф зависимостей

```
app/finance/schema.py (CalcRequest)
  ↑
  ├─ backend/modules/optimizer/model_runner.py
  ├─ backend/modules/optimizer/optimizer.py
  ├─ backend/modules/optimizer/validation.py
  ├─ backend/modules/optimizer/constraints.py
  ├─ backend/tests/test_optimizer.py
  ├─ backend/tests/test_financial_model.py
  └─ backend/tools/validator.py

app/finance/areas.py, revenue.py, costs.py, cashflow.py, metrics.py
  ↑
  └─ backend/modules/optimizer/model_runner.py

app/finance/infra_optimizer.py
  ↑
  ├─ backend/api/routes_optimizer.py
  └─ backend/tests/test_infra_optimizer.py

app/analysis/ahp.py, site_eval.py
  ↑
  ├─ backend/tests/test_ahp.py
  └─ backend/tests/test_ahp_and_site_index.py

app/geo/analyzer.py
  ↑
  └─ backend/tests/test_geo.py
```

**Циклических зависимостей не обнаружено** ✅

---

## Рекомендации

### Критичные (Приоритет 1)

1. **Создать `backend/models/calc_request.py`**
   - Перенести `CalcRequest` из `app/finance/schema.py`
   - Обновить импорты в optimizer (4 файла)

2. **Перенести финансовые модули:**
   - `app/finance/areas.py` → `backend/modules/finance/areas.py`
   - `app/finance/revenue.py` → `backend/modules/finance/revenue.py`
   - `app/finance/costs.py` → `backend/modules/finance/costs.py`
   - `app/finance/cashflow.py` → `backend/modules/finance/cashflow.py`
   - `app/finance/profiles.py` → `backend/modules/finance/profiles.py`

3. **Обновить тесты:**
   - Заменить `from app.*` → `from backend.*` в 6 файлах

4. **Удалить дубль:**
   - Объединить `backend/core/finance_engine.py` и `backend/modules/finance/engine.py`

### Важные (Приоритет 2)

5. **Интегрировать Neo4j с AHP:**
   - Создать `backend/modules/ahp/service.py`
   - Обновить `backend/api/routes_ahp.py`
   - Добавить endpoints: `/api/ahp/criteria`, `/api/ahp/weights`

6. **Перенести аналитические модули:**
   - `app/analysis/ahp.py` → `backend/modules/ahp/ahp_core.py`
   - `app/analysis/site_eval.py` → `backend/modules/ahp/site_evaluator.py`

7. **Перенести гео-модули:**
   - `app/geo/analyzer.py` → `backend/modules/geo/analyzer.py`

### Оптимизация (Приоритет 3)

8. **Пометить `app/` как DEPRECATED:**
   - Создать `disser/app/README_DEPRECATED.md`
   - Запретить новые импорты из `app/` (pre-commit hook)

9. **Документировать API:**
   - Swagger/OpenAPI для всех endpoints
   - Примеры запросов/ответов

10. **CI/CD проверки:**
    - Запретить `from app.*` в backend
    - Автотесты на каждый PR

---

## План рефакторинга

**Создана задача:** `agents/architect/TASKS/task_20251118_refactoring_migration.md`

**Этапы:**
1. Анализ зависимостей (30 мин)
2. Миграция CalcRequest (20 мин)
3. Рефакторинг optimizer (40 мин)
4. Миграция модулей app → backend (2-3 часа)
5. Рефакторинг тестов (1 час)
6. Объединение engine дублей (30 мин)
7. Интеграция Neo4j + AHP (1 час)
8. Финальная проверка (30 мин)

**Время:** ~6-7 часов

**Критерии приёмки:**
- ✅ 0 импортов `from app.*` в backend
- ✅ Все тесты проходят
- ✅ Нет lint/mypy ошибок
- ✅ API работает
- ✅ Neo4j интегрирован с AHP

---

## Риски

| Риск | Вероятность | Влияние | Митигация |
|------|-------------|---------|-----------|
| Изменение сигнатур функций | Высокая | Высокое | Unit-тесты для каждой функции |
| Циклические импорты | Низкая | Высокое | Граф зависимостей |
| Сломанные тесты | Средняя | Среднее | Фиксить сразу после каждой задачи |
| Neo4j не установлен | Высокая | Низкое | Мок-режим обязателен |

---

## Заключение

Миграция **частично завершена**:
- ✅ Создана структура backend
- ✅ Neo4j инфраструктура готова
- ⚠️ Остались зависимости на `app/`
- ⚠️ Neo4j не подключен к API

**Необходимо:** Рефакторинг по задаче `task_20251118_refactoring_migration.md`

**Следующий шаг:** Передать задачу исполнителю.

---

**Архитектор:** AI Architect Agent  
**Подпись:** [AUTOMATED REPORT]  
**Дата:** 2025-11-18

