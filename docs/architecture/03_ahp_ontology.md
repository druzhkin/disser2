# Архитектура МАИ и онтологии

## Диаграмма классов

```mermaid
classDiagram
    class KRTOntology {
        +nodes: List~OntologyNode~
        +relations: List~OntologyRelation~
        +add_node(node: OntologyNode): None
        +add_relation(relation: OntologyRelation): None
        +get_node_by_id(node_id: str): OntologyNode
        +get_children(parent_id: str): List~OntologyNode~
        +get_leaf_criteria(): List~OntologyNode~
        +build_criteria_hierarchy(): None
        +to_dict(): Dict
    }

    class OntologyNode {
        +id: str
        +name: str
        +node_type: NodeType
        +weight: float
        +parent_id: Optional[str]
        +properties: Dict
        +to_dict(): Dict
    }

    class OntologyRelation {
        +source_id: str
        +target_id: str
        +relation_type: str
        +weight: float
        +properties: Dict
        +to_dict(): Dict
    }

    class OntologyRepository {
        +connection: Neo4jConnection
        +driver: GraphDatabase
        +save_ontology(ontology: KRTOntology): int
        +load_criteria_hierarchy(): List
        +get_criteria_weights(): Dict
        +add_land_plot(plot_id, name, area_ga): bool
        +evaluate_plot_against_criterion(plot_id, criterion_id, score): bool
        +get_plot_evaluations(plot_id): Dict
    }

    class AHPWeightsCalculator {
        +use_neo4j: bool
        +repository: OntologyRepository
        +get_weights_from_ontology(): Dict
        +get_criteria_hierarchy(): List
        +get_default_weights(): Dict
        +calculate_weights(ahp_result): Dict
    }

    class Neo4jConnection {
        +driver: GraphDatabase
        +verify_connectivity(): bool
        +is_available(): bool
        +close(): None
    }

    KRTOntology --> OntologyNode: contains
    KRTOntology --> OntologyRelation: contains
    OntologyRepository --> KRTOntology: persists
    OntologyRepository --> Neo4jConnection: uses
    AHPWeightsCalculator --> OntologyRepository: loads from
    AHPWeightsCalculator --> Neo4jConnection: checks connection
```

## Иерархия критериев МАИ

```
Инвестиционная привлекательность (w=1.0)
│
├── Местоположение (w=0.25)
│   ├── Расстояние от МКАД (w=0.4)
│   ├── Расстояние от центра (w=0.3)
│   └── Транспортная доступность (w=0.3)
│
├── Инфраструктура (w=0.20)
│   ├── Социальные объекты (w=0.5)
│   └── Инженерные сети (w=0.5)
│
├── Экономические показатели (w=0.30)
│   ├── Цена земли (w=0.4)
│   ├── Стоимость строительства (w=0.3)
│   └── Ожидаемая выручка (w=0.3)
│
├── Нормативные ограничения (w=0.15)
│   ├── Плотность застройки (w=0.5)
│   └── Этажность (w=0.5)
│
└── Окружение (w=0.10)
    ├── Промзоны рядом (w=0.6)
    └── Озеленение (w=0.4)
```

## Статистика онтологии

| Метрика | Значение |
|---------|----------|
| Всего нодов | 18 |
| Критериев | 18 |
| Листовых критериев | 12 |
| Отношений (связей) | 18 |
| Максимальная глубина | 3 уровня |
| Сумма весов корня | 1.0 (нормализовано) |

## Cypher запросы

### Создание ноды критерия
```cypher
CREATE (n {
    id: $id,
    name: $name,
    node_type: 'criterion',
    weight: $weight
})
```

### Создание связи parent-child
```cypher
MATCH (a {id: $source_id})
MATCH (b {id: $target_id})
CREATE (a)-[r:HAS_CHILD {weight: $weight}]->(b)
```

### Загрузка иерархии
```cypher
MATCH (c {node_type: 'criterion'})
WHERE NOT (c)<-[:HAS_CHILD]-()
OPTIONAL MATCH (c)-[r:HAS_CHILD]->(child:Criterion)
RETURN c.id, c.name, c.weight, collect(child.id) as children
```

### Получение всех весов
```cypher
MATCH (c {node_type: 'criterion'})
RETURN c.id as id, c.weight as weight
```

## Оценивание участков

### Добавление земельного участка
```cypher
CREATE (p {
    id: $plot_id,
    name: $name,
    node_type: 'land_plot',
    area_ga: $area_ga,
    properties: $properties
})
```

### Оценка по критерию
```cypher
MATCH (p {id: $plot_id})
MATCH (c {id: $criterion_id})
CREATE (p)-[e:EVALUATED_BY {score: $score}]->(c)
```

### Получение профиля оценок
```cypher
MATCH (p {id: $plot_id})-[e:EVALUATED_BY]->(c)
RETURN c.id as criterion_id, e.score as score
ORDER BY c.weight DESC
```

## Fallback режим

Если Neo4j недоступна:
- Система использует in-memory KRTOntology
- Веса загружаются из DEFAULT_CRITERIA
- Все методы возвращают валидные результаты
- Логируются предупреждения

## Интеграция с МАИ

```python
# Использование с Neo4j
calc = AHPWeightsCalculator(use_neo4j=True)
weights = calc.get_weights_from_ontology()

# Fallback на дефолтные веса
calc = AHPWeightsCalculator(use_neo4j=False)
weights = calc.get_default_weights()
```

