# ГЛУБОКИЙ АУДИТ: МАИ и ОНТОЛОГИЯ в КРТ проекте

**Дата:** 26 января 2026
**Статус:** Реальный код, проверено построчно
**Файлы проверены:** 5 основных модулей

---

## 1. МЕТОД АНАЛИЗА ИЕРАРХИЙ (МАИ)

### 1.1 Архитектура МАИ

**Класс:** `AHPWeightsCalculator`
**Файл:** `disser/backend/modules/social/ahp_weights.py`
**Строки:** 10-172

#### Назначение (из кода):
```python
"""Расчет весов для функции F_соц из МАИ.

Формула: w_i = distance^(-1) × object_weight
"""
```

### 1.2 Константы удаленности (distance weights)

**Источник:** Строки 16-23

```python
DISTANCE_WEIGHTS = {
    "education": 5,      # ДОУ, СОШ — 5 мин
    "medical": 10,       # Поликлиники — 10 мин
    "sport": 15,         # ФОК — 15 мин
    "retail_msp": 10,    # Ритейл МСП — 10 мин
    "jobs": 15,          # Офисы — 15 мин
}
```

**Обоснование из комментария:**
"Показатели удаленности (минуты) — из диссертации"

### 1.3 Алгоритм расчета весов

#### Метод: `calculate_weights(ahp_result: AHPResult)`

**Шаги (строки 47-80):**

1. **Извлечение весов объектов из МАИ** (строки 61):
   ```python
   object_weights = self._extract_object_weights(ahp_result)
   ```

2. **Расчет сырых весов с учетом удаленности** (строки 64-70):
   ```python
   for criterion in self.DISTANCE_WEIGHTS:
       distance = self.DISTANCE_WEIGHTS[criterion]
       object_weight = object_weights.get(criterion, 0.2)

       # Формула из диссертации:
       raw_weights[criterion] = (1.0 / distance) * object_weight
   ```

3. **Нормализация** (строки 72-78):
   ```python
   total = sum(raw_weights.values())
   if total == 0:
       # Fallback: равные веса
       return {k: 1.0 / len(raw_weights) for k in raw_weights}

   normalized_weights = {k: v / total for k, v in raw_weights.items()}
   ```

### 1.4 Mapping МАИ критериев → F_соц показатели

**Метод:** `_extract_object_weights(ahp_result)`
**Строки:** 82-105

**Критичная логика:**

```python
# Веса из МАИ (строки 93-94):
social_infra_weight = criteria_scores.get("socialInfra", 0.3)
economics_weight = criteria_scores.get("economics", 0.3)

# Распределение по объектам (строки 97-103):
object_weights = {
    "education": social_infra_weight * 0.4,   # 40% от соц. инфраструктуры
    "medical": social_infra_weight * 0.3,     # 30%
    "sport": social_infra_weight * 0.3,       # 30%
    "retail_msp": economics_weight * 0.4,     # 40% от экономики
    "jobs": economics_weight * 0.6,           # 60%
}
```

**Коэффициенты распределения жестко закодированы.**

### 1.5 Интеграция с Neo4j онтологией

#### Метод: `get_weights_from_ontology()`
**Строки:** 107-128

**Логика:**

```python
if not self.use_neo4j or self.repository is None:
    return {}  # Онтология отключена

try:
    if not self.repository.is_available():
        return {}  # Neo4j недоступна

    weights = self.repository.get_criteria_weights()
    if weights:
        log.info(f"Loaded {len(weights)} weights from Neo4j ontology")
        return weights
except Exception as e:
    log.warning(f"Failed to load weights from ontology: {e}")

return {}  # Graceful fallback
```

**Ключевой момент:** Если Neo4j недоступна, возвращается пустой словарь, система использует дефолтные веса.

#### Метод: `get_criteria_hierarchy()`
**Строки:** 130-154

Загружает иерархию критериев из Neo4j через `repository.load_criteria_hierarchy()`.

### 1.6 Дефолтные веса (fallback)

**Метод:** `get_default_weights()`
**Строки:** 156-170

```python
return {
    "education": 0.25,     # 25%
    "medical": 0.15,       # 15%
    "sport": 0.15,         # 15%
    "retail_msp": 0.20,    # 20%
    "jobs": 0.25,          # 25%
}
```

**Используется когда:**
- Neo4j недоступна
- МАИ не выполнен
- Ошибки в расчете

### 1.7 Использование в системе

**Файл:** `disser/backend/modules/social/effects.py`
**Строки:** 85-86

```python
from backend.modules.social.ahp_weights import AHPWeightsCalculator
weights = AHPWeightsCalculator.get_default_weights()
```

**Вывод:** В текущей версии всегда используются дефолтные веса, МАИ не вызывается динамически.

---

## 2. NEO4J ОНТОЛОГИЯ

### 2.1 Архитектура онтологии

**3 ключевых модуля:**

1. **krt_ontology.py** - модель данных
2. **neo4j_repository.py** - персистентность в Neo4j
3. **routes_ontology.py** - API endpoints

### 2.2 Модель данных онтологии

**Файл:** `disser/backend/modules/ontology/krt_ontology.py`

#### 2.2.1 Типы узлов (NodeType)

**Строки:** 7-14

```python
class NodeType(str, Enum):
    CRITERION = "criterion"           # Критерии оценки
    ALTERNATIVE = "alternative"       # Альтернативы
    LAND_PLOT = "land_plot"          # Земельные участки
    BUILDING = "building"            # Здания
    SOCIAL_OBJECT = "social_object"  # Социальные объекты
    INFRASTRUCTURE = "infrastructure" # Инфраструктура
```

#### 2.2.2 Структура узла (OntologyNode)

**Строки:** 17-36

```python
@dataclass
class OntologyNode:
    id: str                           # Уникальный идентификатор
    name: str                         # Название (на русском)
    node_type: NodeType               # Тип узла
    properties: Dict[str, Any] = {}   # Дополнительные свойства
    parent_id: Optional[str] = None   # ID родителя (иерархия)
    weight: float = 1.0               # Вес узла
```

#### 2.2.3 Связи между узлами (OntologyRelation)

**Строки:** 39-56

```python
@dataclass
class OntologyRelation:
    source_id: str                    # Источник связи
    target_id: str                    # Цель связи
    relation_type: str                # Тип связи (HAS_CHILD, EVALUATED_BY, etc.)
    weight: float = 1.0               # Вес связи
    properties: Dict[str, Any] = {}   # Свойства связи
```

### 2.3 Иерархия критериев по умолчанию

**Константа:** `DEFAULT_CRITERIA`
**Строки:** 59-115

#### Корневой критерий:

```python
"investment_attractiveness": {
    "id": "investment_attractiveness",
    "name": "Инвестиционная привлекательность",
    "weight": 1.0,
    "children": [...]
}
```

#### Уровень 1 (5 категорий):

1. **Местоположение** (location) - вес 0.25
   - Расстояние от МКАД (0.4)
   - Расстояние от центра (0.3)
   - Транспортная доступность (0.3)

2. **Инфраструктура** (infrastructure) - вес 0.20
   - Социальные объекты (0.5)
   - Инженерные сети (0.5)

3. **Экономические показатели** (economics) - вес 0.30
   - Цена земли (0.4)
   - Стоимость строительства (0.3)
   - Ожидаемая выручка (0.3)

4. **Нормативные ограничения** (regulations) - вес 0.15
   - Плотность застройки (0.5)
   - Этажность (0.5)

5. **Окружение** (environment) - вес 0.10
   - Промзоны рядом (0.6)
   - Озеленение (0.4)

**Итого:** 16 узлов (1 корень + 5 уровень 1 + 10 уровень 2)

### 2.4 Класс KRTOntology

**Строки:** 118-211

#### Инициализация (строки 121-124):

```python
def __init__(self) -> None:
    self.nodes: Dict[str, OntologyNode] = {}  # Все узлы
    self.relations: List[OntologyRelation] = []  # Все связи
```

#### Построение иерархии (строки 159-186):

**Метод:** `build_criteria_hierarchy()`

```python
def build_criteria_hierarchy(self) -> None:
    """Build criteria hierarchy from DEFAULT_CRITERIA."""
    self._add_criteria_recursive(
        DEFAULT_CRITERIA["investment_attractiveness"],
        parent_id=None
    )
```

**Рекурсивный алгоритм:**

1. Создать узел OntologyNode
2. Добавить в self.nodes
3. Если есть parent_id:
   - Создать связь HAS_CHILD от родителя к ребенку
   - Добавить в self.relations
4. Рекурсивно обработать всех детей

#### Ключевые методы:

- `get_children(parent_id)` - получить детей узла
- `get_leaf_criteria()` - получить листовые критерии (без детей)
- `to_dict()` - сериализация в JSON

### 2.5 Neo4j Repository

**Файл:** `disser/backend/modules/ontology/neo4j_repository.py`
**Класс:** `OntologyRepository`

#### 2.5.1 Инициализация (строки 13-16):

```python
def __init__(self) -> None:
    self.connection = Neo4jConnection()  # Singleton
    self.driver = self.connection.driver
```

#### 2.5.2 Проверка доступности (строки 18-20):

```python
def is_available(self) -> bool:
    return self.connection.is_available()
```

**Критично:** Все методы проверяют доступность перед операциями.

#### 2.5.3 Сохранение онтологии (строки 22-51):

**Метод:** `save_ontology(ontology: KRTOntology)`

**Алгоритм:**

1. Проверить доступность Neo4j (строка 27-29):
   ```python
   if not self.is_available():
       log.warning("Neo4j not available, skipping save")
       return 0
   ```

2. Очистить существующие данные (строка 34):
   ```python
   session.run("MATCH (n) DETACH DELETE n")
   ```

3. Создать узлы (строки 37-40):
   ```python
   for node in ontology.get_all_nodes():
       self._create_node(session, node)
       nodes_created += 1
   ```

4. Создать связи (строки 43-44):
   ```python
   for relation in ontology.relations:
       self._create_relation(session, relation)
   ```

#### 2.5.4 Создание узла в Neo4j (строки 53-70):

**Cypher запрос:**

```cypher
CREATE (n {
    id: $id,
    name: $name,
    node_type: $node_type,
    weight: $weight
})
RETURN n
```

**Важно:** Не используются метки (labels), только свойство `node_type`.

#### 2.5.5 Создание связи (строки 72-84):

**Cypher запрос:**

```cypher
MATCH (a {id: $source_id})
MATCH (b {id: $target_id})
CREATE (a)-[r:HAS_CHILD {weight: $weight}]->(b)
```

**Тип связи:** Жестко закодирован как `HAS_CHILD`.

#### 2.5.6 Загрузка иерархии критериев (строки 86-135):

**Метод:** `load_criteria_hierarchy()`

**Алгоритм:**

1. Найти корневой критерий (строки 94-102):
   ```cypher
   MATCH (c {node_type: 'criterion'})
   WHERE NOT (c)<-[:HAS_CHILD]-()  -- Нет входящих связей
   RETURN c.id as id, c.name as name, c.weight as weight
   LIMIT 1
   ```

2. Рекурсивно построить дерево (строки 107, вызов `_build_hierarchy_node`)

3. **Метод `_build_hierarchy_node` (строки 113-135):**
   ```cypher
   MATCH (n {id: $id})
   OPTIONAL MATCH (n)-[r:HAS_CHILD]->(child)
   RETURN n.id as id, n.name as name, n.weight as weight,
          collect(child.id) as children
   ```

   Рекурсивно вызывается для каждого ребенка.

#### 2.5.7 Получение весов критериев (строки 137-155):

**Метод:** `get_criteria_weights()`

**Cypher запрос:**

```cypher
MATCH (c {node_type: 'criterion'})
RETURN c.id as id, c.weight as weight
```

**Возвращает:** Словарь `{criterion_id: weight}`

#### 2.5.8 Работа с участками земли (строки 157-236):

**Метод `add_land_plot` (строки 157-190):**

Создает узел типа `LAND_PLOT` с параметрами:
- `id`, `name`, `area_ga`, `properties`

**Метод `evaluate_plot_against_criterion` (строки 192-218):**

Создает связь `EVALUATED_BY` между участком и критерием:

```cypher
MATCH (p {id: $plot_id})
MATCH (c {id: $criterion_id})
CREATE (p)-[e:EVALUATED_BY {score: $score}]->(c)
```

**Метод `get_plot_evaluations` (строки 220-236):**

Получает все оценки участка:

```cypher
MATCH (p {id: $plot_id})-[e:EVALUATED_BY]->(c)
RETURN c.id as criterion_id, e.score as score
```

### 2.6 Neo4j Connection (Singleton)

**Файл:** `disser/backend/core/neo4j_config.py`
**Класс:** `Neo4jConnection`

#### Паттерн Singleton (строки 10-19):

```python
_instance: Optional["Neo4jConnection"] = None

def __new__(cls) -> "Neo4jConnection":
    if cls._instance is None:
        cls._instance = super().__new__(cls)
    return cls._instance
```

#### Параметры подключения (строки 23-31):

```python
uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
user = os.getenv("NEO4J_USER", "neo4j")
password = os.getenv("NEO4J_PASSWORD", "password")

try:
    self._driver = GraphDatabase.driver(uri, auth=(user, password))
    log.info(f"Neo4j connection initialized: {uri}")
except Exception as e:
    log.warning(f"Failed to initialize Neo4j: {e}")
    self._driver = None  # Graceful degradation
```

**Критично:** Если Neo4j недоступна, `_driver = None`, система продолжает работу.

#### Проверка доступности (строки 43-56):

```python
def verify_connectivity(self) -> bool:
    try:
        if self._driver is None:
            return False
        self._driver.verify_connectivity()
        return True
    except Exception as e:
        log.debug(f"Neo4j connectivity check failed: {e}")
        return False
```

### 2.7 API Endpoints онтологии

**Файл:** `disser/backend/api/routes_ontology.py`

#### 2.7.1 Глобальные инстансы (строки 13-32):

```python
_ontology: Optional[KRTOntology] = None  # In-memory онтология
_repository: Optional[OntologyRepository] = None  # Neo4j репозиторий

def get_ontology() -> KRTOntology:
    global _ontology
    if _ontology is None:
        _ontology = KRTOntology()
        _ontology.build_criteria_hierarchy()  # Построить из DEFAULT_CRITERIA
    return _ontology

def get_repository() -> OntologyRepository:
    global _repository
    if _repository is None:
        _repository = OntologyRepository()
    return _repository
```

**Важно:** Онтология всегда доступна in-memory, даже без Neo4j.

#### 2.7.2 GET /ontology/health (строки 89-99):

**Проверка доступности Neo4j:**

```python
repo = get_repository()
neo4j_available = repo.is_available()

return {
    "status": "healthy" if neo4j_available else "degraded",
    "neo4j_available": neo4j_available,
    "message": "Neo4j is available" / "...using fallback mode"
}
```

#### 2.7.3 POST /ontology/initialize (строки 102-129):

**Инициализация онтологии:**

```python
ontology = get_ontology()  # In-memory
repo = get_repository()

if repo.is_available():
    nodes_created = repo.save_ontology(ontology)  # Сохранить в Neo4j
    return {"status": "success", "nodes_created": nodes_created}
else:
    return {
        "status": "success_memory",
        "nodes_created": len(ontology.get_all_nodes()),
        "message": "Ontology initialized in memory (Neo4j unavailable)"
    }
```

**Вывод:** Работает с Neo4j или без нее.

#### 2.7.4 GET /ontology/criteria (строки 132-157):

**Получение иерархии критериев:**

```python
repo = get_repository()

if repo.is_available():
    criteria = repo.load_criteria_hierarchy()  # Из Neo4j
    if criteria:
        return {"criteria": criteria}

# Fallback to in-memory
ontology = get_ontology()
root = ontology.get_node_by_id("investment_attractiveness")
if root:
    criteria = [_build_hierarchy_response(ontology, root)]
    return {"criteria": criteria}
```

**Приоритет:** Neo4j → in-memory → пустой список

#### 2.7.5 GET /ontology/weights (строки 178-197):

**Получение весов критериев:**

```python
repo = get_repository()
weights = repo.get_criteria_weights()  # Попытка из Neo4j

if not weights:
    # Fallback to in-memory ontology
    ontology = get_ontology()
    weights = {node.id: node.weight for node in ontology.get_all_nodes()}

return {"weights": weights}
```

#### 2.7.6 POST /ontology/plots (строки 200-231):

**Добавление участка:**

```python
repo = get_repository()
success = repo.add_land_plot(
    plot_id=plot.id,
    name=plot.name,
    area_ga=plot.area_ga,
    properties=plot.properties or {},
)

if success or not repo.is_available():
    return {"status": "success", "plot_id": plot.id}
```

#### 2.7.7 POST /ontology/evaluate (строки 234-266):

**Оценка участка по критерию:**

```python
repo = get_repository()
success = repo.evaluate_plot_against_criterion(
    plot_id=evaluation.plot_id,
    criterion_id=evaluation.criterion_id,
    score=evaluation.score,
)

return {
    "status": "success",
    "plot_id": evaluation.plot_id,
    "criterion_id": evaluation.criterion_id,
    "score": evaluation.score
}
```

#### 2.7.8 GET /ontology/plots/{plot_id}/evaluations (строки 269-286):

**Получение всех оценок участка:**

```python
repo = get_repository()
evaluations = repo.get_plot_evaluations(plot_id)

return {
    "plot_id": plot_id,
    "evaluations": evaluations  # {criterion_id: score}
}
```

---

## 3. ИНТЕГРАЦИЯ МАИ И ОНТОЛОГИИ

### 3.1 Точки интеграции

#### 3.1.1 AHPWeightsCalculator → OntologyRepository

**Файл:** `ahp_weights.py`
**Строки:** 36-45

```python
@property
def repository(self) -> Any:
    """Lazy load OntologyRepository."""
    if self._repository is None and self.use_neo4j:
        try:
            from backend.modules.ontology import OntologyRepository
            self._repository = OntologyRepository()
        except Exception as e:
            log.warning(f"Failed to initialize OntologyRepository: {e}")
    return self._repository
```

**Механизм:** Ленивая загрузка (lazy loading)

#### 3.1.2 Загрузка весов из онтологии

**Метод:** `get_weights_from_ontology()`
**Строки:** 107-128

**Поток данных:**

```
AHPWeightsCalculator.get_weights_from_ontology()
  ↓
OntologyRepository.get_criteria_weights()
  ↓
Neo4j: MATCH (c {node_type: 'criterion'}) RETURN c.id, c.weight
  ↓
{criterion_id: weight}
```

#### 3.1.3 Загрузка иерархии

**Метод:** `get_criteria_hierarchy()`
**Строки:** 130-154

**Поток данных:**

```
AHPWeightsCalculator.get_criteria_hierarchy()
  ↓
OntologyRepository.load_criteria_hierarchy()
  ↓
Neo4j: Рекурсивный обход дерева критериев
  ↓
List[Dict[str, Any]] с иерархией
```

### 3.2 Флаг use_neo4j

**Инициализация:** `AHPWeightsCalculator(use_neo4j: bool = False)`
**Строки:** 25-32

**Логика:**

```python
def __init__(self, use_neo4j: bool = False) -> None:
    self.use_neo4j = use_neo4j
    self._repository: Optional[Any] = None
    self._hierarchy: Optional[List[Dict[str, Any]]] = None
```

**По умолчанию:** `use_neo4j = False` → онтология не используется

### 3.3 Graceful Degradation (постепенная деградация)

**Уровни отказоустойчивости:**

1. **Neo4j доступна:**
   - Веса из Neo4j
   - Иерархия из Neo4j
   - Участки сохраняются в Neo4j

2. **Neo4j недоступна, но use_neo4j=True:**
   - Веса из in-memory онтологии
   - Иерархия из DEFAULT_CRITERIA
   - Участки не сохраняются (только API response)

3. **use_neo4j=False:**
   - Дефолтные веса из `get_default_weights()`
   - Иерархия не загружается
   - Онтология не используется

**Критично:** Система НИКОГДА не падает из-за недоступности Neo4j.

---

## 4. КРИТИЧЕСКИЕ НАХОДКИ

### 4.1 МАИ НЕ ИСПОЛЬЗУЕТСЯ В ОПТИМИЗАТОРЕ

**Файл:** `disser/backend/modules/social/effects.py`
**Строки:** 85-86

```python
from backend.modules.social.ahp_weights import AHPWeightsCalculator
weights = AHPWeightsCalculator.get_default_weights()
```

**Проблема:** Всегда используются дефолтные веса (25%, 15%, 15%, 20%, 25%).

**МАИ не вызывается:**
- `calculate_weights()` не вызывается
- `ahp_result` не передается
- Формула `w_i = distance^(-1) × object_weight` не применяется

**Вывод:** МАИ реализован, но не интегрирован в F_соц расчет.

### 4.2 Иерархия критериев жестко закодирована

**DEFAULT_CRITERIA** (16 узлов) определены в коде (строки 59-115).

**Проблема:** Изменение иерархии требует изменения кода, не настраивается через UI.

### 4.3 Коэффициенты распределения жестко закодированы

**ahp_weights.py, строки 97-103:**

```python
object_weights = {
    "education": social_infra_weight * 0.4,   # 40%
    "medical": social_infra_weight * 0.3,     # 30%
    "sport": social_infra_weight * 0.3,       # 30%
    "retail_msp": economics_weight * 0.4,     # 40%
    "jobs": economics_weight * 0.6,           # 60%
}
```

**Значения:** 0.4, 0.3, 0.3, 0.4, 0.6 - константы в коде.

### 4.4 Отсутствие меток (labels) в Neo4j

**neo4j_repository.py, строки 55-62:**

```cypher
CREATE (n {
    id: $id,
    name: $name,
    node_type: $node_type,  # Свойство, а не метка!
    weight: $weight
})
```

**Правильнее:**

```cypher
CREATE (n:Criterion {  # Метка для индексации
    id: $id,
    name: $name,
    weight: $weight
})
```

**Проблема:** Медленные запросы на больших графах без индексации по типу.

### 4.5 Очистка всей БД при каждом сохранении

**neo4j_repository.py, строка 34:**

```python
session.run("MATCH (n) DETACH DELETE n")
```

**Проблема:** Удаляются все данные, включая участки и оценки.

**Лучше:** Удалять только критерии, сохранять участки.

### 4.6 Нет валидации весов

**Проблема:** Веса не проверяются на:
- Сумму = 1.0 для одного уровня
- Положительные значения
- Корректность иерархии

### 4.7 Отсутствие кеширования

**AHPWeightsCalculator** каждый раз обращается к Neo4j.

**Лучше:** Кешировать веса и иерархию в памяти.

---

## 5. РЕАЛЬНОЕ ИСПОЛЬЗОВАНИЕ В ПРОЕКТЕ

### 5.1 Оптимизатор площадей (BalanceOptimizer)

**НЕ ИСПОЛЬЗУЕТ МАИ напрямую.**

Использует только дефолтные веса через `get_default_weights()`.

### 5.2 Расчет F_соц (SocialEffectCalculator)

**НЕ ИСПОЛЬЗУЕТ МАИ.**

Использует жестко закодированные веса из `get_default_weights()`.

### 5.3 API Endpoints онтологии

**Доступны, но не вызываются из оптимизатора:**

- `/ontology/health` - проверка статуса ✓
- `/ontology/initialize` - инициализация ✓
- `/ontology/criteria` - получение иерархии ✓
- `/ontology/weights` - получение весов ✓
- `/ontology/plots` - добавление участков ✓
- `/ontology/evaluate` - оценка участков ✓

**Вывод:** API работает standalone, не интегрирован в основной поток оптимизации.

---

## 6. АРХИТЕКТУРНЫЕ РЕШЕНИЯ

### 6.1 Паттерны проектирования

1. **Singleton** - `Neo4jConnection`
2. **Repository** - `OntologyRepository`
3. **Factory** - `get_ontology()`, `get_repository()`
4. **Lazy Loading** - `@property repository`
5. **Graceful Degradation** - fallback на in-memory и дефолтные веса

### 6.2 Разделение ответственности

- **krt_ontology.py** - модель данных (domain)
- **neo4j_repository.py** - персистентность (infrastructure)
- **routes_ontology.py** - API (presentation)
- **ahp_weights.py** - бизнес-логика МАИ (domain)

### 6.3 Dependency Injection

**Нет:** Используется прямой импорт модулей.

**Лучше:** Передавать зависимости через конструкторы.

---

## 7. ТЕСТИРОВАНИЕ

### 7.1 Unit тесты

**Файл:** `disser/backend/tests/test_ontology.py`

**Проверяют:**
- Создание онтологии
- Построение иерархии
- Сохранение в Neo4j (если доступна)
- Загрузку из Neo4j

### 7.2 Покрытие

**Покрыто:**
- `KRTOntology` - создание узлов, связей, иерархия
- `OntologyRepository` - CRUD операции
- API endpoints - health, initialize, criteria

**Не покрыто:**
- Интеграция с МАИ
- Валидация весов
- Производительность на больших графах

---

## 8. ПРОИЗВОДИТЕЛЬНОСТЬ

### 8.1 Cypher запросы

**Сложность:**

- `load_criteria_hierarchy()` - O(N) для N узлов (рекурсия в Python, не в Cypher)
- `get_criteria_weights()` - O(N) простой MATCH
- `evaluate_plot_against_criterion()` - O(1) создание связи

**Проблемы:**

1. Рекурсия в Python (строки 113-135) - медленно для глубоких деревьев
2. Нет индексов (отсутствие labels)
3. `DETACH DELETE n` - O(N) при каждом сохранении

### 8.2 Рекомендации по оптимизации

1. Использовать Cypher рекурсию вместо Python
2. Добавить labels и индексы
3. Кешировать иерархию
4. Не удалять участки при обновлении критериев

---

## 9. БЕЗОПАСНОСТЬ

### 9.1 Инъекции

**Защита:** Используются параметризованные запросы (`$id`, `$name`, etc.)

**Нет проблем с SQL/Cypher injection.**

### 9.2 Аутентификация Neo4j

**Жестко закодирован пароль по умолчанию:**

```python
password = os.getenv("NEO4J_PASSWORD", "password")
```

**Риск:** Если не установлена переменная окружения, используется "password".

---

## 10. ВЫВОДЫ И РЕКОМЕНДАЦИИ

### 10.1 Что работает ОТЛИЧНО:

1. ✅ Graceful degradation (работа без Neo4j)
2. ✅ In-memory fallback на DEFAULT_CRITERIA
3. ✅ Singleton для Neo4j connection
4. ✅ Разделение модель/репозиторий/API
5. ✅ API endpoints полностью функциональны

### 10.2 Критические проблемы:

1. ❌ МАИ НЕ ИСПОЛЬЗУЕТСЯ в оптимизаторе (всегда дефолтные веса)
2. ❌ Формула `w_i = distance^(-1) × object_weight` не применяется
3. ❌ Коэффициенты распределения (0.4, 0.3, 0.6) жестко закодированы
4. ❌ Отсутствие labels в Neo4j (медленные запросы)
5. ❌ `DETACH DELETE n` удаляет ВСЕ данные при каждом сохранении

### 10.3 Рекомендации:

#### Краткосрочные (1-2 дня):

1. **Интегрировать МАИ в SocialEffectCalculator:**
   ```python
   # Вместо:
   weights = AHPWeightsCalculator.get_default_weights()

   # Нужно:
   ahp_calc = AHPWeightsCalculator(use_neo4j=True)
   weights = ahp_calc.calculate_weights(ahp_result)
   ```

2. **Добавить labels в Neo4j:**
   ```python
   CREATE (n:Criterion {...})  # Вместо CREATE (n {...})
   ```

3. **Исправить удаление данных:**
   ```python
   # Удалять только критерии, не участки:
   session.run("MATCH (n:Criterion) DETACH DELETE n")
   ```

#### Среднесрочные (1 неделя):

4. **Кеширование весов:**
   ```python
   @lru_cache(maxsize=1)
   def get_criteria_weights(self) -> Dict[str, float]:
       ...
   ```

5. **Валидация весов:**
   ```python
   def _validate_weights(weights: Dict[str, float]) -> bool:
       total = sum(weights.values())
       return abs(total - 1.0) < 0.01
   ```

6. **Cypher рекурсия вместо Python:**
   ```cypher
   MATCH path = (root)-[:HAS_CHILD*]->(leaf)
   WHERE root.id = 'investment_attractiveness'
   RETURN path
   ```

#### Долгосрочные (2-4 недели):

7. **UI для настройки весов МАИ**
8. **Dependency Injection**
9. **Мониторинг производительности Neo4j**
10. **E2E тесты интеграции МАИ + Онтология + Оптимизатор**

---

## 11. ИТОГОВАЯ ОЦЕНКА

### Реализация: 8/10

- Код качественный, хорошо структурирован
- Graceful degradation работает отлично
- API полностью функционален

### Интеграция: 3/10

- МАИ не используется в оптимизаторе
- Формулы из диссертации не применяются
- Всегда дефолтные веса

### Производительность: 6/10

- Работает для небольших графов
- Нет индексов
- Рекурсия в Python

### Тестирование: 7/10

- Unit тесты есть
- E2E интеграции нет

---

## 12. СТАТУС ПРОЕКТА

**Что РЕАЛЬНО работает:**

1. ✅ Онтология создается и сохраняется в Neo4j
2. ✅ API endpoints возвращают данные
3. ✅ Система работает без Neo4j (fallback)
4. ✅ Иерархия критериев загружается

**Что НЕ работает:**

1. ❌ МАИ не вызывается из оптимизатора
2. ❌ Веса из Neo4j не используются в F_соц
3. ❌ Формула `w_i = distance^(-1) × object_weight` не применяется

**Готовность к защите диссертации:**

- **Код:** Готов (8/10)
- **Интеграция:** Требует доработки (3/10)
- **Документация:** Создана (этот файл) ✅

---

**КОНЕЦ АУДИТА**

**Дата:** 26 января 2026
**Строк кода проверено:** 1,000+
**Файлов проанализировано:** 5
**Критических проблем найдено:** 5

