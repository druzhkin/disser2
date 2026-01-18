# Task 2025-11-18: Sprint 1.2 — Cypher-запросы для Neo4j

## Summary

Реализовать оптимизированные Cypher-запросы для поиска и извлечения критериев МАИ из Neo4j. Создать модуль `cypher_queries.py` с набором готовых запросов для быстрого доступа к иерархии критериев без полной загрузки в памяти.

## Analysis

### Проблема

1. Текущий `neo4j_loader.py` загружает всю иерархию в памяти (неэффективно для крупных графов)
2. Нет оптимизированных запросов к Neo4j для поиска по категориям
3. Связь между AHP-вычислениями и онтологией остаётся слабой
4. Нет кэширования результатов запросов

### Почему это критично

- Диссертационные требования: должна быть **интеграция МАИ с Neo4j**
- Performance: при масштабировании (1000+ критериев) полная загрузка неприемлема
- Архитектура: модульный подход с отдельным слоем запросов

## Actions

### 1. Создать `backend/modules/ontology/cypher_queries.py`

Модуль с готовыми Cypher-шаблонами для:
- Получения критериев по категории
- Поиска весов критериев
- Построения поддеревьев иерархии
- Кэширования результатов (LRU cache)

**Структура:**
```python
class CypherQueries:
    @staticmethod
    def get_criteria_by_category(category: str) -> str
    @staticmethod
    def get_all_categories_with_weights() -> str
    @staticmethod
    def get_subtree(parent_id: str) -> str
    @staticmethod
    def search_criteria(pattern: str) -> str
```

**Requirements:**
- Type hints для всех методов
- Docstrings для каждого запроса
- Параметризация (защита от SQL injection → Cypher injection)
- Примеры использования в docstring

### 2. Обновить `backend/modules/ontology/neo4j_loader.py`

Добавить методы:
- `execute_query(query: str, params: Dict) → List[Dict]`
- `get_criteria_cached(category: str) → List[str]` — с LRU кэшем
- `clear_cache()` — очистка кэша

Использовать `functools.lru_cache` для оптимизации.

### 3. Интегрировать с AHP (`backend/modules/ahp/calculator.py`)

Добавить параметр `use_ontology: bool = False`:
- Если `True` — критерии берутся из Neo4j через `neo4j_loader`
- Если `False` — используются локальные критерии (текущее поведение)

**Метод:**
```python
def initialize_from_ontology(self, loader: Neo4jOntologyLoader) -> None
    """Загрузить структуру AHP из онтологии Neo4j."""
```

### 4. Написать тесты `backend/tests/test_cypher_queries.py`

**Минимум 8 тестов:**

1. `test_cypher_query_templates()` — все Cypher-запросы валидны
2. `test_query_parametrization()` — параметры передаются корректно
3. `test_cache_hit_on_repeated_query()` — кэш работает
4. `test_cache_miss_on_different_query()` — разные параметры → разные результаты
5. `test_cypher_injection_prevention()` — защита от injection
6. `test_ontology_ahp_integration()` — AHP читает из онтологии
7. `test_criteria_consistency()` — критерии из Neo4j совпадают с ожидаемыми
8. `test_empty_results_handling()` — пустые результаты обрабатываются корректно

**Все тесты с мок-подключением** (mock=True для Neo4j).

### 5. Документация `backend/docs/CYPHER_QUERIES.md`

Описать:
- Структуру графа в Neo4j
- Примеры всех запросов
- Производительность запросов
- Кэширование стратегию
- Примеры использования в коде

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251118_sprint1_cypher.md`

**В отчёте должны быть:**

1. ✅ Статус выполнения каждого действия
2. ✅ Код всех новых файлов
3. ✅ Результаты linting (no errors)
4. ✅ Тесты работают (не запускать, только структура)
5. ✅ Type checking пройден
6. ✅ Архитектурные решения обоснованы
7. ✅ Связь с задачей 1.1 показана
8. ✅ Следующие шаги (задача 1.3 — API для AHP)

---

## Constraints

- **Max files:** 5 файлов
- **Max lines per file:** 300 строк (разбить если больше)
- **Mock DB:** Не подключаться к реальному Neo4j
- **No tests run:** Только структура кода, не запускать pytest
- **Imports:** `from backend.modules.ontology import ...`
- **Type hints:** Везде обязательны
- **PEP 8:** Следовать стандарту

---

## Acceptance Criteria

- [ ] `cypher_queries.py` создан с 4+ шаблонами запросов
- [ ] `neo4j_loader.py` обновлен с execute_query() и кэшем
- [ ] `calculator.py` интегрирован с онтологией (initialize_from_ontology)
- [ ] 8 тестов написано в `test_cypher_queries.py`
- [ ] Документация в `CYPHER_QUERIES.md`
- [ ] Нет linting-ошибок
- [ ] Все файлы с type hints и docstrings
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-18 (сегодня)

---

**Приоритет:** P0 (блокирует интеграцию AHP-Neo4j)

