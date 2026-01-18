# ЗАДАЧА: Реализация Neo4j онтологии КРТ

**Дата:** 2025-11-27
**Приоритет:** 🔴 КРИТИЧЕСКИЙ
**Время:** 4-6 часов
**Статус:** TODO
**Источник:** Claude Opus 4.5

---

## КОНТЕКСТ

Проект готов на **85%**. Критический пробел: **Neo4j онтология - 0%**.

**Что есть:**
- ✅ TepCalculator, SocialFx, BalanceOptimizer
- ✅ Финансовая модель (855 формул, валидация < 1%)
- ✅ API, Frontend, 51+ тестов

**Что отсутствует:**
- ❌ Neo4j онтология (нужна для научной новизны диссертации)
- ❌ Семантическое представление знаний о КРТ
- ❌ Интеграция онтологии с МАИ весами

---

## ЦЕЛЬ

Создать онтологический модуль для структурирования знаний предметной области КРТ и интеграции с МАИ.

---

## ЭТАП 1: Настройка Neo4j (1 час)

### 1.1 Установка зависимостей

```bash
cd disser/backend
pip install neo4j rdflib owlready2
```

### 1.2 Обновить requirements.txt

```txt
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

### 1.4 Запустить Neo4j (Docker)

```bash
docker run -d \
  --name neo4j-krt \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
```

**Проверка:**
```bash
python -c "from backend.core.neo4j_config import Neo4jConnection; print(Neo4jConnection().verify_connectivity())"
```

---

## ЭТАП 2: Модель онтологии (1.5 часа)

### 2.1 Создать структуру модуля

**Файл:** `backend/modules/ontology/__init__.py`

```python
"""Ontology module for KRT domain knowledge."""
from .krt_ontology import KRTOntology
from .neo4j_repository import OntologyRepository

__all__ = ["KRTOntology", "OntologyRepository"]
```

### 2.2 Модель онтологии

**Файл:** `backend/modules/ontology/krt_ontology.py`

**Компоненты:**
- `NodeType` (Enum): CRITERION, ALTERNATIVE, LAND_PLOT, BUILDING, SOCIAL_OBJECT, INFRASTRUCTURE
- `OntologyNode` (dataclass): id, name, node_type, properties, parent_id
- `OntologyRelation` (dataclass): source_id, target_id, relation_type, weight
- `KRTOntology` (dataclass): nodes, relations, методы

**Иерархия критериев МАИ:**
```python
DEFAULT_CRITERIA = {
    "investment_attractiveness": {
        "name": "Инвестиционная привлекательность",
        "children": [
            {
                "id": "location",
                "name": "Местоположение",
                "weight": 0.25,
                "children": [
                    {"id": "distance_mkad", "name": "Расстояние от МКАД", "weight": 0.4},
                    {"id": "distance_center", "name": "Расстояние от центра", "weight": 0.3},
                    {"id": "transport", "name": "Транспортная доступность", "weight": 0.3},
                ]
            },
            {
                "id": "infrastructure",
                "name": "Инфраструктура",
                "weight": 0.20,
                "children": [
                    {"id": "social_objects", "name": "Социальные объекты", "weight": 0.5},
                    {"id": "utilities", "name": "Инженерные сети", "weight": 0.5},
                ]
            },
            {
                "id": "economics",
                "name": "Экономические показатели",
                "weight": 0.30,
                "children": [
                    {"id": "land_price", "name": "Цена земли", "weight": 0.4},
                    {"id": "construction_cost", "name": "Стоимость строительства", "weight": 0.3},
                    {"id": "expected_revenue", "name": "Ожидаемая выручка", "weight": 0.3},
                ]
            },
            {
                "id": "regulations",
                "name": "Нормативные ограничения",
                "weight": 0.15,
                "children": [
                    {"id": "density_limit", "name": "Плотность застройки", "weight": 0.5},
                    {"id": "height_limit", "name": "Этажность", "weight": 0.5},
                ]
            },
            {
                "id": "environment",
                "name": "Окружение",
                "weight": 0.10,
                "children": [
                    {"id": "industrial_zones", "name": "Промзоны рядом", "weight": 0.6},
                    {"id": "green_areas", "name": "Озеленение", "weight": 0.4},
                ]
            },
        ]
    }
}
```

**Методы:**
- `add_node(node: OntologyNode)`
- `add_relation(relation: OntologyRelation)`
- `get_node_by_id(node_id: str) -> Optional[OntologyNode]`
- `get_children(parent_id: str) -> List[OntologyNode]`
- `build_criteria_hierarchy()` - построить иерархию из DEFAULT_CRITERIA

**См. полный код в исходной задаче OPUS (строки 114-281)**

### 2.3 Neo4j репозиторий

**Файл:** `backend/modules/ontology/neo4j_repository.py`

**Класс:** `OntologyRepository`

**Методы:**
- `save_ontology(ontology: KRTOntology)` - сохранить всю онтологию
- `_create_node(session, node)` - создать ноду в Neo4j
- `_create_relation(session, relation)` - создать связь
- `load_criteria_hierarchy() -> List[Dict]` - загрузить иерархию для МАИ
- `get_criteria_weights() -> Dict[str, float]` - получить веса
- `add_land_plot(plot_id, name, properties)` - добавить участок
- `evaluate_plot_against_criterion(plot_id, criterion_id, score)` - оценка участка

**Cypher запросы:**
```python
# Создание ноды
CREATE (n:Criterion {
    id: $id,
    name: $name,
    node_type: $node_type,
    parent_id: $parent_id,
    properties: $properties
})

# Создание связи
MATCH (a {id: $source_id})
MATCH (b {id: $target_id})
CREATE (a)-[r:HAS_CHILD {weight: $weight}]->(b)

# Загрузка иерархии
MATCH (c:Criterion)
OPTIONAL MATCH (c)-[r:HAS_CHILD]->(child:Criterion)
RETURN c.id, c.name, c.properties, c.parent_id, collect(child.id) as children
```

**См. полный код в исходной задаче OPUS (строки 283-410)**

---

## ЭТАП 3: Интеграция с МАИ (0.5 часа)

### 3.1 Обновить AHP модуль

**Файл:** `backend/modules/tep/social_fx.py` (или создать `ahp_weights.py`)

Добавить метод для загрузки весов из Neo4j:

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
        """Default weights (текущие МАИ веса из проекта)."""
        return {
            "housing": 0.35,
            "kindergarten": 0.20,
            "school": 0.20,
            "healthcare": 0.15,
            "retail": 0.05,
            "parking": 0.05
        }
```

---

## ЭТАП 4: API Endpoints (1 час)

### 4.1 Создать роутер

**Файл:** `backend/api/routes_ontology.py`

**Endpoints:**

| Метод | Path | Описание |
|-------|------|----------|
| GET | `/api/ontology/health` | Проверка Neo4j подключения |
| POST | `/api/ontology/initialize` | Инициализация онтологии |
| GET | `/api/ontology/criteria` | Получить иерархию критериев |
| GET | `/api/ontology/weights` | Получить веса МАИ |
| POST | `/api/ontology/plots` | Добавить земельный участок |
| POST | `/api/ontology/evaluate` | Оценить участок по критерию |

**Модели Pydantic:**
```python
class CriterionCreate(BaseModel):
    id: str
    name: str
    weight: float
    parent_id: Optional[str] = None

class PlotCreate(BaseModel):
    id: str
    name: str
    area_ga: float
    coordinates: Optional[Dict] = None
    properties: Dict = {}

class PlotEvaluation(BaseModel):
    plot_id: str
    criterion_id: str
    score: float
```

**См. полный код роутера в исходной задаче OPUS (строки 462-579)**

### 4.2 Зарегистрировать в main.py

**Файл:** `backend/main.py`

```python
from backend.api.routes_ontology import router as ontology_router

app.include_router(ontology_router, prefix="/api")
```

---

## ЭТАП 5: Тесты (1 час)

### 5.1 Unit тесты

**Файл:** `backend/tests/test_ontology.py`

**Тесты:**

#### TestKRTOntology (5 тестов)
- `test_create_empty_ontology` - создание пустой онтологии
- `test_add_node` - добавление ноды
- `test_build_criteria_hierarchy` - построение иерархии
- `test_get_children` - получение детей ноды
- `test_criteria_weights_sum` - сумма весов = 1.0

#### TestOntologyNode (2 теста)
- `test_create_criterion_node` - создание критерия
- `test_create_land_plot_node` - создание участка

**Запуск:**
```bash
cd disser
python -m pytest backend/tests/test_ontology.py -v
```

**См. полный код тестов в исходной задаче OPUS (строки 599-694)**

### 5.2 API тесты (опционально)

**Файл:** `backend/tests/test_ontology_api.py`

```python
def test_health_endpoint(client):
    response = client.get("/api/ontology/health")
    assert response.status_code == 200
    assert "status" in response.json()

def test_initialize_ontology(client):
    response = client.post("/api/ontology/initialize")
    assert response.status_code == 200
    assert response.json()["nodes_created"] > 5

def test_get_criteria(client):
    response = client.get("/api/ontology/criteria")
    assert response.status_code == 200
    assert "criteria" in response.json()
```

---

## ЭТАП 6: Проверка и документация (0.5 часа)

### 6.1 Проверка подключения

```bash
cd disser/backend
python -c "from backend.core.neo4j_config import Neo4jConnection; conn = Neo4jConnection(); print('Connected:', conn.verify_connectivity())"
```

### 6.2 Инициализация через API

```bash
# Запустить сервер
cd disser
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

# В другом терминале
curl -X POST http://localhost:8000/api/ontology/initialize

# Проверить критерии
curl http://localhost:8000/api/ontology/criteria
```

### 6.3 Обновить README

Добавить в `disser/README.md`:

```markdown
## Neo4j Онтология

### Запуск Neo4j

\`\`\`bash
docker run -d \
  --name neo4j-krt \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
\`\`\`

### Инициализация онтологии

\`\`\`bash
curl -X POST http://localhost:8000/api/ontology/initialize
\`\`\`

### Проверка

- Web UI: http://localhost:7474
- API health: http://localhost:8000/api/ontology/health
```

---

## КРИТЕРИИ ПРИЁМКИ

✅ Neo4j подключается без ошибок
✅ Онтология инициализируется с иерархией критериев МАИ
✅ API endpoints работают (`/api/ontology/*`)
✅ Тесты проходят (минимум 5 unit тестов)
✅ AHPWeightsCalculator может загружать веса из Neo4j
✅ Type hints 100%
✅ Docstrings для всех классов и методов
✅ Fallback на дефолтные веса если Neo4j недоступен

---

## ФАЙЛЫ (ИТОГО)

**Новые файлы:**
```
backend/
├── core/
│   └── neo4j_config.py          (NEW: 50 строк)
├── modules/
│   └── ontology/                (NEW: папка)
│       ├── __init__.py          (NEW: 5 строк)
│       ├── krt_ontology.py      (NEW: 280 строк)
│       └── neo4j_repository.py  (NEW: 130 строк)
├── api/
│   └── routes_ontology.py       (NEW: 120 строк)
└── tests/
    └── test_ontology.py         (NEW: 100 строк)
```

**Измененные файлы:**
```
backend/
├── main.py                      (UPDATE: +2 строки - роутер)
├── requirements.txt             (UPDATE: +3 строки - зависимости)
└── modules/tep/
    └── social_fx.py             (UPDATE: +30 строк - AHP интеграция)
```

**Итого:** ~685 строк нового кода

---

## ВАЖНЫЕ ЗАМЕЧАНИЯ

1. **Fallback режим** - если Neo4j недоступен, система работает с дефолтными весами
2. **Приоритет** - сначала модель онтологии (ЭТАПЫ 1-2), потом Neo4j интеграция (ЭТАПЫ 3-4)
3. **Не трогать** существующие модули без необходимости
4. **Docker опционален** - можно использовать локальный Neo4j или вообще отложить на потом
5. **Type hints обязательны** - для всех функций и классов

---

## ПОРЯДОК ВЫПОЛНЕНИЯ

1. ЭТАП 1 (1ч) → Настройка Neo4j, Docker, конфигурация
2. ЭТАП 2 (1.5ч) → Модель онтологии (krt_ontology.py, neo4j_repository.py)
3. ЭТАП 5 (1ч) → Тесты (test_ontology.py) - можно параллельно с ЭТАПОМ 2
4. ЭТАП 4 (1ч) → API endpoints (routes_ontology.py, main.py)
5. ЭТАП 3 (0.5ч) → Интеграция с МАИ (social_fx.py)
6. ЭТАП 6 (0.5ч) → Проверка, документация

**Общее время:** 4-6 часов

---

## ЕСЛИ НЕ ХВАТАЕТ ВРЕМЕНИ

**Минимальный вариант (2-3 часа):**
- ЭТАП 1: Только конфигурация (без Docker)
- ЭТАП 2: Только модель онтологии (без Neo4j репозитория)
- ЭТАП 5: Только 3 unit теста
- ЭТАП 4: Только `/health` и `/initialize` endpoints

**Полный вариант (4-6 часов):** Все этапы

---

**Архитектор:** AI Architect
**Источник задачи:** Claude Opus 4.5
**Дата:** 2025-11-27

