# Задача: Рефакторинг архитектуры после миграции

**Дата:** 2025-11-18  
**Статус:** К выполнению  
**Приоритет:** Критический

---

## Контекст

После миграции проекта выявлены архитектурные проблемы:
- Дублирование кода между `disser/app/` и `disser/backend/`
- 15 файлов в `backend/` импортируют из `app.*`
- Neo4j инфраструктура работает только в мок-режиме

---

## Анализ зависимостей

### app.finance используется в:
1. `backend/modules/optimizer/model_runner.py` — импорт CalcRequest, compute_areas, revenue_stream, costs, cashflow, metrics
2. `backend/api/routes_optimizer.py` — импорт optimize_infrastructure
3. `backend/modules/optimizer/optimizer.py` — импорт CalcRequest
4. `backend/modules/optimizer/validation.py` — импорт CalcRequest
5. `backend/modules/optimizer/constraints.py` — импорт CalcRequest

### app.analysis используется в:
6. `backend/tests/test_ahp.py` — normalize_weights, site_score
7. `backend/tests/test_ahp_and_site_index.py` — normalize_weights, site_score, evaluate_site

### app.geo используется в:
8. `backend/tests/test_geo.py` — haversine_m, find_objects_within_radius, deficit_score

### Дубли:
- `backend/core/finance_engine.py` VS `backend/modules/finance/engine.py`
- `app/finance/schema.CalcRequest` VS `backend/models/finance_inputs.py` (частично)

---

## Задачи для Исполнителя

### Задача 1: Миграция схем данных
**Приоритет:** Критический

**Цель:** Создать единую схему CalcRequest в backend.models

**Шаги:**
1. Изучить `app/finance/schema.py` (CalcRequest, Site, Mix, Price, Cost, Calendar, Finance)
2. Сравнить с `backend/models/finance_inputs.py` и `backend/models/finance.py`
3. Создать `backend/models/calc_request.py` с полной схемой CalcRequest
4. Добавить в `backend/models/__init__.py`

**Критерии:**
- ✅ CalcRequest доступен через `from backend.models import CalcRequest`
- ✅ Все вложенные модели (Site, Mix, Price, Cost, Calendar, Finance) включены
- ✅ Валидация сохранена (model_validator, field_validator)
- ✅ Type hints корректны
- ✅ Без lint ошибок

---

### Задача 2: Миграция финансовых функций
**Приоритет:** Критический

**Цель:** Перенести функции из app.finance в backend.modules.finance

**Шаги:**
1. Изучить `app/finance/areas.py` (compute_areas)
2. Изучить `app/finance/revenue.py` (revenue_stream)
3. Изучить `app/finance/costs.py` (capex_stream, opex_stream, tax_stream)
4. Изучить `app/finance/cashflow.py` (fcf_stream)
5. Изучить `app/finance/metrics.py` (npv, irr, payback, roi)
6. Сравнить с существующими в `backend/modules/finance/`
7. Интегрировать недостающие функции в `backend/modules/finance/`

**Файлы для обновления:**
- `backend/modules/finance/areas.py` (создать если нет)
- `backend/modules/finance/streams.py` (создать для revenue/capex/opex/cashflow)
- `backend/modules/finance/metrics.py` (дополнить)
- `backend/modules/finance/__init__.py` (экспорт)

**Критерии:**
- ✅ Все функции доступны через `from backend.modules.finance import ...`
- ✅ Функции используют CalcRequest из backend.models
- ✅ Без зависимостей от app.*
- ✅ Тесты не сломаны (запуск НЕ требуется, только проверка импортов)

---

### Задача 3: Рефакторинг model_runner.py
**Приоритет:** Высокий

**Цель:** Заменить импорты app.* на backend.* в optimizer

**Файлы:**
- `backend/modules/optimizer/model_runner.py`
- `backend/modules/optimizer/optimizer.py`
- `backend/modules/optimizer/validation.py`
- `backend/modules/optimizer/constraints.py`

**Шаги:**
1. Заменить `from app.finance.schema import CalcRequest` → `from backend.models import CalcRequest`
2. Заменить `from app.finance.areas import compute_areas` → `from backend.modules.finance import compute_areas`
3. Заменить `from app.finance.revenue import revenue_stream` → `from backend.modules.finance import revenue_stream`
4. Аналогично для costs, cashflow, metrics

**Критерии:**
- ✅ Импорты обновлены
- ✅ Без синтаксических ошибок
- ✅ mypy pass (проверка типов)

---

### Задача 4: Рефакторинг routes_optimizer.py
**Приоритет:** Средний

**Цель:** Заменить app.finance.infra_optimizer

**Файл:** `backend/api/routes_optimizer.py`

**Шаги:**
1. Найти `app/finance/infra_optimizer.py`
2. Проверить есть ли аналог в backend.modules
3. Если нет — создать `backend/modules/optimizer/infrastructure.py`
4. Перенести функцию optimize_infrastructure
5. Обновить импорт в routes_optimizer.py

**Критерии:**
- ✅ `from backend.modules.optimizer import optimize_infrastructure`
- ✅ API endpoint работает (только проверка импортов, НЕ запускать)

---

### Задача 5: Рефакторинг analysis модулей
**Приоритет:** Низкий

**Цель:** Перенести app.analysis в backend.modules

**Файлы:**
- `app/analysis/ahp.py` → `backend/modules/ahp/core.py` (или дополнить существующий)
- `app/analysis/site_eval.py` → `backend/modules/ahp/site_eval.py`
- `app/geo/analyzer.py` → `backend/modules/geo/analyzer.py` (создать)

**Шаги:**
1. Изучить `app/analysis/ahp.py` (normalize_weights, site_score)
2. Проверить `backend/modules/ahp/calculator.py`
3. Дополнить недостающими функциями
4. Аналогично для site_eval, geo

**Критерии:**
- ✅ Все функции доступны в backend.modules
- ✅ Тесты обновлены (импорты)

---

### Задача 6: Удаление дублей finance_engine.py
**Приоритет:** Средний

**Цель:** Объединить два finance_engine

**Файлы:**
- `backend/core/finance_engine.py` (старый)
- `backend/modules/finance/engine.py` (новый)

**Шаги:**
1. Сравнить содержимое обоих файлов
2. Выявить уникальные функции из `core/finance_engine.py`
3. Интегрировать их в `modules/finance/engine.py`
4. Удалить `backend/core/finance_engine.py`
5. Обновить импорты (если есть)

**Критерии:**
- ✅ Только один файл: `backend/modules/finance/engine.py`
- ✅ Вся функциональность сохранена
- ✅ Нет сломанных импортов

---

### Задача 7: Обновление тестов
**Приоритет:** Средний

**Цель:** Убрать зависимости app.* из тестов

**Файлы:**
- `backend/tests/test_ahp.py`
- `backend/tests/test_optimizer.py`
- `backend/tests/test_financial_model.py`
- `backend/tests/test_ahp_and_site_index.py`
- `backend/tests/test_infra_optimizer.py`
- `backend/tests/test_geo.py`
- `backend/tests/unit/test_dissertation_compliance.py`

**Шаги:**
1. Заменить импорты `from app.* import ...` на `from backend.* import ...`
2. Проверить что импорты резолвятся
3. НЕ запускать тесты (правило проекта)

**Критерии:**
- ✅ Все импорты обновлены
- ✅ Без синтаксических ошибок
- ✅ mypy pass

---

### Задача 8: Финальная проверка
**Приоритет:** Критический

**Цель:** Убедиться что app.* больше не используется

**Шаги:**
1. `grep -r "from app\." disser/backend/` — результат пустой
2. `grep -r "import app\." disser/backend/` — результат пустой
3. Проверка lint: `ruff check disser/backend/` (если настроен)
4. Проверка типов: `mypy disser/backend/` (если настроен)

**Критерии:**
- ✅ Нет импортов app.* в backend/
- ✅ Нет критических lint ошибок
- ✅ mypy pass или допустимые warning

---

## Следующий этап (после рефакторинга)

### Задача 9: Neo4j интеграция с AHP
**Цель:** Подключить Neo4j к реальному API

**Файлы:**
- `backend/api/routes_ahp.py` (создать если нет)
- `backend/modules/ahp/calculator.py`

**Шаги:**
1. Создать endpoint `/api/ahp/hierarchy` для получения иерархии
2. Использовать `Neo4jOntologyLoader` из `backend/modules/ontology/neo4j_loader.py`
3. Добавить параметр `mock` в query params для тестирования
4. Endpoint возвращает: categories, indicators, weights

---

## Ограничения

- ❌ НЕ запускать тесты (правило проекта)
- ❌ НЕ устанавливать пакеты без подтверждения
- ✅ Максимум 5 файлов за раз
- ✅ Type hints обязательны
- ✅ Русские комментарии и docstrings

---

## Ожидаемый результат

После выполнения всех задач:
1. `disser/app/` не используется в `disser/backend/`
2. Все схемы данных в `backend/models/`
3. Вся бизнес-логика в `backend/modules/`
4. API маршруты используют только backend.*
5. Тесты используют только backend.*
6. Нет дублирования кода

---

## Метрики

| Метрика | До рефакторинга | После |
|---------|-----------------|-------|
| Импорты app.* в backend | 23 | 0 |
| Дублей finance_engine | 2 | 1 |
| Неиспользуемый код (LOC) | ~3000 | 0 |
| Тесты с app.* | 7 | 0 |


