# Онтология КРТ — Документация

## Обзор

Онтология для оценки инвестиционной привлекательности участков комплексного развития территорий (КРТ).

**Файл:** `backend/ontology/krt_ontology.json`
**Версия:** 1.0
**Дата создания:** 2025-11-19

---

## Структура онтологии

### Иерархия (4 уровня)

```
ROOT (Инвестиционная оценка)
├─ CATEGORY (Категория верхнего уровня)
│  ├─ SUBCATEGORY (Подкатегория)
│  │  └─ CRITERION (Критерий оценки)
```

### Основные категории (10 шт.)

| ID | Название | Вес | Описание |
|----|----------|-----|----------|
| `location_params` | Параметры локации | 0.75 | Расположение относительно МКАД, расстояния |
| `education` | Образование | 0.5 | Школы, детские сады, доступность |
| `sport` | Спорт | 0.1 | Спортивные объекты, площадки |
| `medical` | Медицина | 0.5 | Поликлиники, больницы |
| `retail` | Торговля | 0.5 | Магазины, ТЦ, МСП |
| `transport` | Транспорт | 0.25 | Метро, дороги, магистрали |
| `competitive` | Конкурентное окружение | 0.25 | Существующие проекты |
| `restrictions` | Градостроительные ограничения | 0.25 | ППТ, высотность, плотность |
| `territory_development` | Планировка территории | 0.1 | Проект планировки |
| `ecology` | ЗОУИТ | 0.1 | Зоны ограничений |

---

## Примеры узлов

### 1. Параметры локации (location_params)

```json
{
  "id": "location_params",
  "name": "Параметры локации",
  "weight": 0.75,
  "type": "category",
  "children": [
    {
      "id": "location_mkad",
      "name": "Внутри МКАД",
      "weight": 0.75,
      "children": [
        {"id": "mkad_within_2km", "name": "До 2 км от центра", "weight": 0.5},
        {"id": "mkad_2_10km", "name": "До 10 км до центра", "weight": 0.1}
      ]
    }
  ]
}
```

### 2. Образование (education)

```json
{
  "id": "education",
  "name": "Образование",
  "weight": 0.5,
  "children": [
    {
      "id": "education_schools",
      "name": "Школы",
      "weight": 0.1,
      "children": [
        {"id": "education_kindergarten", "name": "Дошкольное", "weight": 0.1},
        {"id": "education_walk_10min", "name": "До 10 минут пешей доступности", "weight": 0.3}
      ]
    }
  ]
}
```

### 3. Транспорт (transport)

```json
{
  "id": "transport",
  "name": "Транспорт",
  "weight": 0.25,
  "children": [
    {"id": "transport_cemetery", "name": "Кладбище", "weight": 0.04},
    {"id": "transport_service", "name": "Обслуживание транспорта", "weight": 0.16},
    {"id": "transport_metro_walk_5min", "name": "До 5 мин до метро", "weight": 0.1}
  ]
}
```

---

## Загрузка в Neo4j

### Вариант 1: Python скрипт

```bash
cd backend
python scripts/load_krt_ontology.py
```

**Переменные окружения:**
```bash
export NEO4J_URI=bolt://localhost:7687
export NEO4J_USER=neo4j
export NEO4J_PASSWORD=your_password
```

### Вариант 2: Программно

```python
from backend.scripts.load_krt_ontology import KRTOntologyLoader

loader = KRTOntologyLoader(
    uri="bolt://localhost:7687",
    user="neo4j",
    password="password"
)

# Загрузить онтологию
loader.load_ontology("backend/ontology/krt_ontology.json")

# Проверить
stats = loader.verify_ontology()
print(f"Loaded {stats['node_count']} nodes")

# Получить категории
categories = loader.get_categories()
for cat in categories:
    print(f"{cat['name']}: {cat['weight']}")

loader.close()
```

---

## Cypher запросы

### Получить все категории

```cypher
MATCH (root:OntologyNode {type: 'root'})-[:HAS_CHILD]->(cat:OntologyNode)
RETURN cat.id, cat.name, cat.weight
ORDER BY cat.weight DESC
```

### Получить критерии для категории

```cypher
MATCH (cat:OntologyNode {id: 'education'})-[:HAS_CHILD*]->(crit)
RETURN crit.id, crit.name, crit.weight, crit.type
ORDER BY crit.weight DESC
```

### Получить путь от корня до критерия

```cypher
MATCH path = (root:OntologyNode {type: 'root'})-[:HAS_CHILD*]->(crit:OntologyNode {id: 'education_walk_10min'})
RETURN nodes(path)
```

### Получить все критерии с весами выше 0.5

```cypher
MATCH (n:OntologyNode)
WHERE n.weight >= 0.5
RETURN n.id, n.name, n.weight, n.type
ORDER BY n.weight DESC
```

### Получить максимальную глубину иерархии

```cypher
MATCH path = (root:OntologyNode {type: 'root'})-[:HAS_CHILD*]->(leaf)
WHERE NOT (leaf)-[:HAS_CHILD]->()
RETURN length(path) as depth, nodes(path)
ORDER BY depth DESC
LIMIT 1
```

---

## Интеграция с МАИ

### Mapping: Онтология → AHP критерии

Онтология содержит **детальные критерии** оценки участков.
МАИ работает с **агрегированными критериями** (5 шт.).

**Mapping:**

| AHP Критерий | Онтология (категории) | Вес |
|--------------|----------------------|-----|
| `accessibility` | `location_params` + `transport` | 0.5 |
| `ecology` | `ecology` | 0.1 |
| `transport` | `transport` | 0.25 |
| `socialInfra` | `education` + `sport` + `medical` | 1.1 |
| `economics` | `retail` + `competitive` | 0.75 |

### Пример интеграции

```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader
from backend.modules.ahp.calculator import AHP_Calculator
from backend.models.ahp import AHPWeights

# 1. Загрузить веса из онтологии
ontology = Neo4jOntologyLoader(uri, user, password)
categories = ontology.get_categories()

# 2. Агрегировать в AHP критерии
ahp_weights = AHPWeights(
    accessibility=categories['location_params']['weight'] * 0.5 + categories['transport']['weight'] * 0.5,
    ecology=categories['ecology']['weight'],
    transport=categories['transport']['weight'],
    socialInfra=categories['education']['weight'] + categories['sport']['weight'] + categories['medical']['weight'],
    economics=categories['retail']['weight'] + categories['competitive']['weight']
)

# 3. Нормализовать веса (сумма = 1)
total = sum([
    ahp_weights.accessibility,
    ahp_weights.ecology,
    ahp_weights.transport,
    ahp_weights.socialInfra,
    ahp_weights.economics
])
ahp_weights.accessibility /= total
ahp_weights.ecology /= total
ahp_weights.transport /= total
ahp_weights.socialInfra /= total
ahp_weights.economics /= total

# 4. Рассчитать МАИ
ahp_calc = AHP_Calculator()
ahp_result = ahp_calc.calculate_from_weights(ahp_weights)

print(f"Site index: {ahp_result.siteIndex}")
```

---

## API Endpoints (будущие)

### GET /api/ontology/categories

Получить список категорий верхнего уровня.

**Response:**
```json
{
  "categories": [
    {
      "id": "location_params",
      "name": "Параметры локации",
      "weight": 0.75
    },
    {
      "id": "education",
      "name": "Образование",
      "weight": 0.5
    }
  ]
}
```

### GET /api/ontology/criteria/{category_id}

Получить критерии для категории.

**Response:**
```json
{
  "category_id": "education",
  "criteria": [
    {
      "id": "education_kindergarten",
      "name": "Дошкольное",
      "weight": 0.1,
      "type": "criterion"
    }
  ]
}
```

---

## Статистика онтологии

После загрузки в Neo4j:

```python
loader = KRTOntologyLoader(...)
stats = loader.verify_ontology()

# Ожидаемые значения:
# - node_count: ~120+ узлов
# - relation_count: ~120+ связей
# - max_depth: 3-4 уровня
# - type_counts: {
#     'root': 1,
#     'category': 10,
#     'subcategory': ~30,
#     'criterion': ~80
#   }
```

---

## Использование в диссертации

### Глава 2: Методология

**Раздел 2.1: Онтология критериев оценки**

"Разработана онтология критериев оценки инвестиционной привлекательности участков КРТ, содержащая 10 категорий верхнего уровня и 120+ детальных критериев. Онтология реализована в Neo4j для обеспечения эффективного доступа и навигации по иерархии критериев."

**Диаграмма:**
```
Инвестиционная оценка (ROOT)
├─ Параметры локации (0.75) ← САМЫЙ ВАЖНЫЙ
│  ├─ Внутри МКАД (0.75)
│  └─ Расстояние (0.1)
├─ Образование (0.5)
├─ Медицина (0.5)
└─ ...
```

### Глава 3: Реализация

**Раздел 3.2: База знаний (Neo4j)**

"Онтология загружается в графовую БД Neo4j для обеспечения:
- Быстрой навигации по иерархии
- Гибкого расширения критериев
- Интеграции с МАИ через Cypher запросы"

---

## Расширение онтологии

### Добавить новый критерий

1. Открыть `backend/ontology/krt_ontology.json`
2. Найти нужную категорию
3. Добавить новый узел:

```json
{
  "id": "education_university",
  "name": "Университеты",
  "weight": 0.4,
  "type": "criterion"
}
```

4. Загрузить заново:

```bash
python backend/scripts/load_krt_ontology.py
```

### Добавить новую категорию

```json
{
  "id": "safety",
  "name": "Безопасность",
  "weight": 0.3,
  "type": "category",
  "children": [
    {
      "id": "safety_police",
      "name": "Полиция",
      "weight": 0.5,
      "type": "subcategory"
    }
  ]
}
```

---

## Troubleshooting

### Ошибка: "Could not connect to Neo4j"

**Решение:**
1. Проверить Neo4j запущен: `systemctl status neo4j`
2. Проверить порт: `netstat -an | grep 7687`
3. Проверить креды в `.env`

### Ошибка: "Node already exists"

**Решение:**
Очистить БД перед загрузкой:

```cypher
MATCH (n:OntologyNode) DETACH DELETE n
```

Или в скрипте:

```python
loader.clear_ontology()
loader.load_ontology(...)
```

---

## Контакты и поддержка

**Файлы:**
- Онтология: `backend/ontology/krt_ontology.json`
- Загрузчик: `backend/scripts/load_krt_ontology.py`
- Документация: `backend/docs/KRT_ONTOLOGY.md`

**Тесты:**
- `backend/tests/test_krt_ontology.py` (TODO)

**Автор:** AI Architect
**Дата:** 2025-11-19

