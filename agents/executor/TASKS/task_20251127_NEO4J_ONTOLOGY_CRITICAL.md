# ЗАДАЧА: Реализация Neo4j онтологии КРТ

**Дата:** 2025-11-27
**Приоритет:** КРИТИЧЕСКИЙ
**Время:** 4-6 часов
**Статус:** TODO
**Источник:** OPUS 4.5

---

## КОНТЕКСТ

Проект готов на 85%, но **Neo4j онтология = 0%** — это критично для научной новизны диссертации.

**Что есть:**
- TepCalculator, SocialFx, BalanceOptimizer
- Финансовая модель (855 формул)
- МАИ веса (hardcoded в `backend/modules/tep/weights.py`)

**Что нужно:**
- Онтология КРТ в Neo4j
- Иерархия критериев МАИ
- Интеграция с AHP модулем

---

## ЗАДАЧА

Реализовать онтологический модуль для структурирования знаний предметной области КРТ.

---

## ШАГ 1: Настройка Neo4j (30 мин)

### 1.1 Установить зависимости

```bash
cd disser/backend
pip install neo4j rdflib owlready2
```

### 1.2 Добавить в requirements.txt

```
neo4j>=5.0.0
rdflib>=6.0.0
owlready2>=0.40
```

### 1.3 Создать конфигурацию

**Файл:** `backend/core/neo4j_config.py`

```python
"""Neo4j configuration and connection management."""
from neo4j import GraphDatabase
from typing import Optional
import os

class Neo4jConnection:
    """Singleton connection manager for Neo4j."""

    _instance: Optional["Neo4jConnection"] = None
    _driver = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._driver is None:
            uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            user = os.getenv("NEO4J_USER", "neo4j")
            password = os.getenv("NEO4J_PASSWORD", "password")
            self._driver = GraphDatabase.driver(uri, auth=(user, password))

    @property
    def driver(self):
        return self._driver

    def close(self):
        if self._driver:
            self._driver.close()

    def verify_connectivity(self) -> bool:
        """Check if Neo4j is available."""
        try:
            self._driver.verify_connectivity()
            return True
        except Exception:
            return False
```

---

## ШАГ 2: Создать модель онтологии (60 мин)

### 2.1 Init модуля

**Файл:** `backend/modules/ontology/__init__.py`

```python
"""Ontology module for KRT domain knowledge."""
from .krt_ontology import KRTOntology
from .neo4j_repository import OntologyRepository

__all__ = ["KRTOntology", "OntologyRepository"]
```

### 2.2 Модель онтологии

**Файл:** `backend/modules/ontology/krt_ontology.py`

**Ключевые компоненты:**
- `NodeType` enum (Criterion, Alternative, LandPlot, Building, SocialObject)
- `OntologyNode` dataclass
- `OntologyRelation` dataclass
- `KRTOntology` класс с иерархией критериев МАИ

**Критерии по умолчанию:**
```
investment_attractiveness (root)
├── location (25%)
│   ├── distance_mkad (40%)
│   ├── distance_center (30%)
│   └── transport (30%)
├── infrastructure (20%)
│   ├── social_objects (50%)
│   └── utilities (50%)
├── economics (30%)
│   ├── land_price (40%)
│   ├── construction_cost (30%)
│   └── expected_revenue (30%)
├── regulations (15%)
│   ├── density_limit (50%)
│   └── height_limit (50%)
└── environment (10%)
    ├── industrial_zones (60%)
    └── green_areas (40%)
```

**Методы:**
- `add_node()` / `add_relation()`
- `get_node_by_id()` / `get_children()`
- `build_criteria_hierarchy()` - построение иерархии
- `_build_hierarchy_recursive()` - рекурсивный обход

**Полный код см. в:** `TASK_CURSOR_NEO4J_ONTOLOGY.md` строки 114-281

### 2.3 Neo4j репозиторий

**Файл:** `backend/modules/ontology/neo4j_repository.py`

**Класс:** `OntologyRepository`

**Методы:**
- `save_ontology(ontology)` - сохранить в Neo4j
- `_create_node(session, node)` - создать node
- `_create_relation(session, relation)` - создать relation
- `load_criteria_hierarchy()` - загрузить иерархию для AHP
- `get_criteria_weights()` - получить веса критериев
- `add_land_plot(plot_id, name, properties)` - добавить участок
- `evaluate_plot_against_criterion(plot_id, criterion_id, score)` - оценка

**Полный код см. в:** `TASK_CURSOR_NEO4J_ONTOLOGY.md` строки 283-410

---

## ШАГ 3: Интеграция с МАИ (45 мин)

### 3.1 Обновить AHP модуль

**Файл:** `backend/modules/tep/weights.py` (или создать новый `ahp_weights.py`)

**Добавить:**
```python
from backend.modules.ontology import OntologyRepository

class AHPWeightsCalculator:
    """AHP weights calculator with Neo4j integration."""

    def __init__(self, use_neo4j: bool = False):
        self.use_neo4j = use_neo4j
        self._repository = None

    @property
    def repository(self) -> OntologyRepository:
        if self._repository is None:
            self._repository = OntologyRepository()
        return self._repository

    def get_weights_from_ontology(self) -> Dict[str, float]:
        """Load weights from Neo4j ontology."""
        if not self.use_neo4j:
            return self.get_default_weights()

        try:
            return self.repository.get_criteria_weights()
        except Exception:
            # Fallback to defaults if Neo4j unavailable
            return self.get_default_weights()

    def get_criteria_hierarchy(self) -> List[Dict]:
        """Get full criteria hierarchy from Neo4j."""
        if not self.use_neo4j:
            return []

        return self.repository.load_criteria_hierarchy()

    def get_default_weights(self) -> Dict[str, float]:
        """Return hardcoded default weights."""
        return {
            "housing": 0.35,
            "kindergarten": 0.20,
            "school": 0.20,
            "healthcare": 0.15,
            "retail": 0.05,
            "parking": 0.05
        }
```

**Важно:** Fallback на дефолтные веса если Neo4j недоступен!

---

## ШАГ 4: API Endpoints (60 мин)

### 4.1 Создать роутер

**Файл:** `backend/api/routes_ontology.py`

**Endpoints:**

| Method | Path | Описание |
|--------|------|---------|
| GET | `/api/ontology/health` | Проверка Neo4j подключения |
| POST | `/api/ontology/initialize` | Инициализация онтологии |
| GET | `/api/ontology/criteria` | Получить иерархию критериев |
| GET | `/api/ontology/weights` | Получить веса для AHP |
| POST | `/api/ontology/plots` | Добавить земельный участок |
| POST | `/api/ontology/evaluate` | Оценить участок по критерию |

**Pydantic models:**
- `CriterionCreate`
- `PlotCreate`
- `PlotEvaluation`

**Полный код см. в:** `TASK_CURSOR_NEO4J_ONTOLOGY.md` строки 461-579

### 4.2 Зарегистрировать в main.py

**Файл:** `backend/main.py`

**Добавить:**
```python
from backend.api.routes_ontology import router as ontology_router

app.include_router(ontology_router, prefix="/api")
```

---

## ШАГ 5: Тесты (60 мин)

### 5.1 Unit тесты

**Файл:** `backend/tests/test_ontology.py`

**Тесты:**

**TestKRTOntology:**
- `test_create_empty_ontology()` - пустая онтология
- `test_add_node()` - добавление узла
- `test_build_criteria_hierarchy()` - построение иерархии
- `test_get_children()` - получение детей
- `test_criteria_weights_sum()` - сумма весов = 1.0

**TestOntologyNode:**
- `test_create_criterion_node()` - создание критерия
- `test_create_land_plot_node()` - создание участка

**Минимум:** 7 тестов

**Полный код см. в:** `TASK_CURSOR_NEO4J_ONTOLOGY.md` строки 599-694

### 5.2 Integration тесты (опционально)

Если Neo4j доступен:
- `test_save_and_load_ontology()`
- `test_get_weights_from_neo4j()`

---

## ШАГ 6: Запуск и проверка (30 мин)

### 6.1 Запустить Neo4j Docker

```bash
docker run -d \
  --name neo4j-krt \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
```

**Проверка:** http://localhost:7474

### 6.2 Проверить подключение

```bash
cd disser/backend
python -c "from backend.core.neo4j_config import Neo4jConnection; print(Neo4jConnection().verify_connectivity())"
```

### 6.3 Запустить тесты

```bash
cd disser/backend
pytest tests/test_ontology.py -v
```

**Ожидается:** 7+ passed

### 6.4 Инициализировать онтологию

```bash
curl -X POST http://localhost:8000/api/ontology/initialize
```

**Ответ:**
```json
{
  "status": "success",
  "nodes_created": 15,
  "relations_created": 14
}
```

### 6.5 Проверить веса

```bash
curl http://localhost:8000/api/ontology/weights
```

---

## КРИТЕРИИ ПРИЕМКИ

✅ **Обязательно:**
- [ ] `neo4j_config.py` создан
- [ ] `modules/ontology/` создана (3 файла)
- [ ] `routes_ontology.py` создан
- [ ] Роутер зарегистрирован в `main.py`
- [ ] `test_ontology.py` создан (минимум 7 тестов)
- [ ] Все тесты проходят
- [ ] API endpoints работают (даже без Neo4j - fallback)
- [ ] Type hints 100%
- [ ] Docstrings везде

✅ **Опционально (если Neo4j установлен):**
- [ ] Neo4j подключается без ошибок
- [ ] Онтология инициализируется через API
- [ ] AHP загружает веса из Neo4j

---

## СТРУКТУРА ФАЙЛОВ

**Новые файлы:**
```
backend/
├── core/
│   └── neo4j_config.py               ← НОВЫЙ (80 строк)
├── modules/
│   └── ontology/                     ← НОВАЯ ПАПКА
│       ├── __init__.py               ← НОВЫЙ (6 строк)
│       ├── krt_ontology.py           ← НОВЫЙ (280 строк)
│       └── neo4j_repository.py       ← НОВЫЙ (130 строк)
├── api/
│   └── routes_ontology.py            ← НОВЫЙ (180 строк)
└── tests/
    └── test_ontology.py              ← НОВЫЙ (120 строк)
```

**Обновить:**
```
backend/
├── main.py                           ← +2 строки (import + include_router)
├── requirements.txt                  ← +3 строки (neo4j, rdflib, owlready2)
└── modules/tep/
    └── weights.py                    ← Добавить AHPWeightsCalculator (опционально)
```

**Итого:** ~800 строк нового кода

---

## ПОРЯДОК ВЫПОЛНЕНИЯ

1. **Шаг 1** (30 мин) → `neo4j_config.py` + requirements.txt
2. **Шаг 2** (60 мин) → `ontology/` модуль (3 файла)
3. **Шаг 4** (60 мин) → `routes_ontology.py` + регистрация в main.py
4. **Шаг 5** (60 мин) → `test_ontology.py`
5. **Шаг 6** (30 мин) → Запуск и проверка
6. **Шаг 3** (45 мин) → Интеграция с AHP (опционально)

**Общее время:** 4-6 часов

---

## ВАЖНО

### Fallback режим

Если Neo4j недоступен, система должна работать:
```python
# В neo4j_config.py
def verify_connectivity(self) -> bool:
    try:
        self._driver.verify_connectivity()
        return True
    except Exception:
        return False  # ← НЕ падать, вернуть False

# В AHPWeightsCalculator
try:
    return self.repository.get_criteria_weights()
except Exception:
    return self.get_default_weights()  # ← Fallback на дефолт
```

### Не трогать

- `backend/modules/finance/*` - финансовый движок
- `backend/modules/optimizer/*` - оптимизатор
- `backend/models/reconstructed_financial_model.py` - финмодель
- Все тесты кроме `test_ontology.py`

### Линтинг

После каждого файла:
```bash
ruff check backend/core/neo4j_config.py
ruff check backend/modules/ontology/
ruff check backend/api/routes_ontology.py
```

---

## РЕФЕРЕНСЫ

**Полная спецификация:** `TASK_CURSOR_NEO4J_ONTOLOGY.md` (773 строки)

**Критерии МАИ из диссертации:**
- Местоположение (25%)
- Инфраструктура (20%)
- Экономика (30%)
- Нормативы (15%)
- Окружение (10%)

---

**Автор задачи:** AI Architect (на основе OPUS 4.5)
**Для:** Executor Agent
**Дата:** 2025-11-27

