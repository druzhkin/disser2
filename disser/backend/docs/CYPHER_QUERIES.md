# Cypher Queries РґР»СЏ Neo4j РћРЅС‚РѕР»РѕРіРёРё РњРђР

Р”РѕРєСѓРјРµРЅС‚Р°С†РёСЏ Cypher-Р·Р°РїСЂРѕСЃРѕРІ РґР»СЏ СЂР°Р±РѕС‚С‹ СЃ РёРµСЂР°СЂС…РёРµР№ РєСЂРёС‚РµСЂРёРµРІ РњРµС‚РѕРґР° РђРЅР°Р»РёС‚РёС‡РµСЃРєРёС… РРµСЂР°СЂС…РёР№ (РњРђР) РІ Neo4j.

## РЎРѕРґРµСЂР¶Р°РЅРёРµ

1. [РЎС‚СЂСѓРєС‚СѓСЂР° РіСЂР°С„Р°](#СЃС‚СЂСѓРєС‚СѓСЂР°-РіСЂР°С„Р°)
2. [РџСЂРёРјРµСЂС‹ Р·Р°РїСЂРѕСЃРѕРІ](#РїСЂРёРјРµСЂС‹-Р·Р°РїСЂРѕСЃРѕРІ)
3. [РџСЂРѕРёР·РІРѕРґРёС‚РµР»СЊРЅРѕСЃС‚СЊ](#РїСЂРѕРёР·РІРѕРґРёС‚РµР»СЊРЅРѕСЃС‚СЊ)
4. [РљСЌС€РёСЂРѕРІР°РЅРёРµ](#РєСЌС€РёСЂРѕРІР°РЅРёРµ)
5. [РСЃРїРѕР»СЊР·РѕРІР°РЅРёРµ РІ РєРѕРґРµ](#РёСЃРїРѕР»СЊР·РѕРІР°РЅРёРµ-РІ-РєРѕРґРµ)

---

## РЎС‚СЂСѓРєС‚СѓСЂР° РіСЂР°С„Р°

### РЈР·Р»С‹ (Nodes)

```cypher
(:Goal)         - Р“Р»Р°РІРЅР°СЏ С†РµР»СЊ (РРЅРІРµСЃС‚РёС†РёРѕРЅРЅР°СЏ РїСЂРёРІР»РµРєР°С‚РµР»СЊРЅРѕСЃС‚СЊ)
(:Category)     - РљР°С‚РµРіРѕСЂРёСЏ РєСЂРёС‚РµСЂРёРµРІ (Financial, Infrastructure, Social, Environmental)
(:Indicator)    - РРЅРґРёРєР°С‚РѕСЂ/РєСЂРёС‚РµСЂРёР№ (NPV, IRR, School_coverage, Рё С‚.Рґ.)
```

### РЎРІСЏР·Рё (Relationships)

```cypher
(:Goal)-[:HAS_CATEGORY]->(:Category)
(:Category)-[:HAS_INDICATOR]->(:Indicator)
```

### РЎРІРѕР№СЃС‚РІР° (Properties)

**Goal:**
- `id` (string) - РЈРЅРёРєР°Р»СЊРЅС‹Р№ РёРґРµРЅС‚РёС„РёРєР°С‚РѕСЂ
- `name` (string) - РќР°Р·РІР°РЅРёРµ С†РµР»Рё
- `created_at` (datetime) - Р”Р°С‚Р° СЃРѕР·РґР°РЅРёСЏ

**Category:**
- `id` (string) - РЈРЅРёРєР°Р»СЊРЅС‹Р№ РёРґРµРЅС‚РёС„РёРєР°С‚РѕСЂ
- `name` (string) - РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё
- `weight` (float) - Р’РµСЃ РєР°С‚РµРіРѕСЂРёРё (0.0-1.0)
- `description` (string) - РћРїРёСЃР°РЅРёРµ
- `created_at` (datetime) - Р”Р°С‚Р° СЃРѕР·РґР°РЅРёСЏ

**Indicator:**
- `id` (string) - РЈРЅРёРєР°Р»СЊРЅС‹Р№ РёРґРµРЅС‚РёС„РёРєР°С‚РѕСЂ
- `name` (string) - РќР°Р·РІР°РЅРёРµ РёРЅРґРёРєР°С‚РѕСЂР°
- `weight` (float) - Р’РµСЃ РёРЅРґРёРєР°С‚РѕСЂР°
- `description` (string) - РћРїРёСЃР°РЅРёРµ
- `created_at` (datetime) - Р”Р°С‚Р° СЃРѕР·РґР°РЅРёСЏ

---

## РџСЂРёРјРµСЂС‹ Р·Р°РїСЂРѕСЃРѕРІ

### 1. РџРѕР»СѓС‡РёС‚СЊ РєСЂРёС‚РµСЂРёРё РїРѕ РєР°С‚РµРіРѕСЂРёРё

**РњРµС‚РѕРґ:** `CypherQueries.get_criteria_by_category(category)`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (c:Category {name: $category})-[:HAS_INDICATOR]->(i:Indicator)
RETURN i.id as id, i.name as name, i.weight as weight, i.description as description
ORDER BY i.name
```

**РџР°СЂР°РјРµС‚СЂС‹:**
- `$category` - РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё ("Financial", "Infrastructure", "Social", "Environmental")

**РџСЂРёРјРµСЂ РёСЃРїРѕР»СЊР·РѕРІР°РЅРёСЏ:**
```python
from backend.modules.ontology.cypher_queries import CypherQueries

query, params = CypherQueries.get_criteria_by_category("Financial")
# params = {"category": "Financial"}
```

**Р РµР·СѓР»СЊС‚Р°С‚:**
```json
[
  {"id": "NPV", "name": "NPV", "weight": 0.25, "description": "Р§РёСЃС‚Р°СЏ РїСЂРёРІРµРґС‘РЅРЅР°СЏ СЃС‚РѕРёРјРѕСЃС‚СЊ"},
  {"id": "IRR", "name": "IRR", "weight": 0.25, "description": "Р’РЅСѓС‚СЂРµРЅРЅСЏСЏ РЅРѕСЂРјР° РґРѕС…РѕРґРЅРѕСЃС‚Рё"},
  {"id": "Payback", "name": "Payback", "weight": 0.25, "description": "РЎСЂРѕРє РѕРєСѓРїР°РµРјРѕСЃС‚Рё"},
  {"id": "ROI", "name": "ROI", "weight": 0.25, "description": "Р РµРЅС‚Р°Р±РµР»СЊРЅРѕСЃС‚СЊ РёРЅРІРµСЃС‚РёС†РёР№"}
]
```

---

### 2. РџРѕР»СѓС‡РёС‚СЊ РІСЃРµ РєР°С‚РµРіРѕСЂРёРё СЃ РІРµСЃР°РјРё

**РњРµС‚РѕРґ:** `CypherQueries.get_all_categories_with_weights()`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (g:Goal)-[:HAS_CATEGORY]->(c:Category)
RETURN c.name as name, c.weight as weight, c.description as description
ORDER BY c.name
```

**РџСЂРёРјРµСЂ РёСЃРїРѕР»СЊР·РѕРІР°РЅРёСЏ:**
```python
query, params = CypherQueries.get_all_categories_with_weights()
# params = {}
```

**Р РµР·СѓР»СЊС‚Р°С‚:**
```json
[
  {"name": "Environmental", "weight": 0.25, "description": "Р­РєРѕР»РѕРіРёС‡РµСЃРєРёРµ РєСЂРёС‚РµСЂРёРё"},
  {"name": "Financial", "weight": 0.25, "description": "Р¤РёРЅР°РЅСЃРѕРІС‹Рµ РїРѕРєР°Р·Р°С‚РµР»Рё"},
  {"name": "Infrastructure", "weight": 0.25, "description": "РРЅС„СЂР°СЃС‚СЂСѓРєС‚СѓСЂРЅС‹Рµ РєСЂРёС‚РµСЂРёРё"},
  {"name": "Social", "weight": 0.25, "description": "РЎРѕС†РёР°Р»СЊРЅС‹Рµ СЌС„С„РµРєС‚С‹"}
]
```

---

### 3. РџРѕР»СѓС‡РёС‚СЊ РїРѕРґРґРµСЂРµРІРѕ РёРµСЂР°СЂС…РёРё

**РњРµС‚РѕРґ:** `CypherQueries.get_subtree(parent_id)`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH path = (parent {id: $parent_id})-[*1..3]->(child)
RETURN parent, child, relationships(path) as rels
ORDER BY length(path)
```

**РџР°СЂР°РјРµС‚СЂС‹:**
- `$parent_id` - ID СЂРѕРґРёС‚РµР»СЊСЃРєРѕРіРѕ СѓР·Р»Р°

**РџСЂРёРјРµСЂ РёСЃРїРѕР»СЊР·РѕРІР°РЅРёСЏ:**
```python
query, params = CypherQueries.get_subtree("GOAL_INVEST")
# Р’РµСЂРЅС‘С‚ РІСЃРµ Category Рё Indicator РїРѕРґ Goal
```

---

### 4. РџРѕРёСЃРє РєСЂРёС‚РµСЂРёРµРІ

**РњРµС‚РѕРґ:** `CypherQueries.search_criteria(pattern)`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (i:Indicator)
WHERE toLower(i.name) CONTAINS toLower($pattern)
   OR toLower(i.description) CONTAINS toLower($pattern)
RETURN i.id as id, i.name as name, i.description as description
ORDER BY i.name
```

**РџР°СЂР°РјРµС‚СЂС‹:**
- `$pattern` - РЎС‚СЂРѕРєР° РїРѕРёСЃРєР° (СЂРµРіРёСЃС‚СЂРѕРЅРµР·Р°РІРёСЃРёРјР°СЏ)

**РџСЂРёРјРµСЂ РёСЃРїРѕР»СЊР·РѕРІР°РЅРёСЏ:**
```python
query, params = CypherQueries.search_criteria("РґРѕС…РѕРґРЅРѕСЃС‚СЊ")
# РќР°Р№РґС‘С‚ IRR Рё РґСЂСѓРіРёРµ РёРЅРґРёРєР°С‚РѕСЂС‹ СЃ "РґРѕС…РѕРґРЅРѕСЃС‚СЊ" РІ РѕРїРёСЃР°РЅРёРё
```

---

### 5. РџРѕР»СѓС‡РёС‚СЊ РїРѕР»РЅСѓСЋ РёРµСЂР°СЂС…РёСЋ

**РњРµС‚РѕРґ:** `CypherQueries.get_all_hierarchy()`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (g:Goal)-[:HAS_CATEGORY]->(c:Category)-[:HAS_INDICATOR]->(i:Indicator)
RETURN g.name as goal, 
       c.name as category, c.weight as category_weight,
       i.id as indicator_id, i.name as indicator_name, i.weight as indicator_weight
ORDER BY c.name, i.name
```

**РџСЂРёРјРµСЂ РёСЃРїРѕР»СЊР·РѕРІР°РЅРёСЏ:**
```python
query, params = CypherQueries.get_all_hierarchy()
# Р’РµСЂРЅС‘С‚ РїРѕР»РЅСѓСЋ РёРµСЂР°СЂС…РёСЋ Goal -> Categories -> Indicators
```

---

### 6. РЎРѕР·РґР°С‚СЊ СѓР·РµР» Goal

**РњРµС‚РѕРґ:** `CypherQueries.create_goal_node()`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MERGE (g:Goal {id: 'GOAL_INVEST'})
ON CREATE SET g.name = 'РРЅРІРµСЃС‚РёС†РёРѕРЅРЅР°СЏ РїСЂРёРІР»РµРєР°С‚РµР»СЊРЅРѕСЃС‚СЊ РїСЂРѕРµРєС‚Р° РљР Рў',
              g.created_at = datetime()
RETURN g
```

**РћСЃРѕР±РµРЅРЅРѕСЃС‚Рё:**
- `MERGE` СЃРѕР·РґР°С‘С‚ СѓР·РµР» С‚РѕР»СЊРєРѕ РµСЃР»Рё РµРіРѕ РЅРµС‚
- `ON CREATE SET` СѓСЃС‚Р°РЅР°РІР»РёРІР°РµС‚ СЃРІРѕР№СЃС‚РІР° РїСЂРё СЃРѕР·РґР°РЅРёРё

---

### 7. РЎРѕР·РґР°С‚СЊ РєР°С‚РµРіРѕСЂРёСЋ

**РњРµС‚РѕРґ:** `CypherQueries.create_category_node(category_id, name, weight, description)`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (g:Goal {id: 'GOAL_INVEST'})
MERGE (c:Category {id: $category_id})
ON CREATE SET c.name = $name, 
              c.weight = $weight, 
              c.description = $description,
              c.created_at = datetime()
MERGE (g)-[:HAS_CATEGORY]->(c)
RETURN c
```

---

### 8. РЎРѕР·РґР°С‚СЊ РёРЅРґРёРєР°С‚РѕСЂ

**РњРµС‚РѕРґ:** `CypherQueries.create_indicator_node(indicator_id, category_id, name, weight, description)`

**Р—Р°РїСЂРѕСЃ:**
```cypher
MATCH (c:Category {id: $category_id})
MERGE (i:Indicator {id: $indicator_id})
ON CREATE SET i.name = $name,
              i.weight = $weight,
              i.description = $description,
              i.created_at = datetime()
MERGE (c)-[:HAS_INDICATOR]->(i)
RETURN i
```

---

## РџСЂРѕРёР·РІРѕРґРёС‚РµР»СЊРЅРѕСЃС‚СЊ

### РРЅРґРµРєСЃС‹

Р”Р»СЏ РѕРїС‚РёРјРёР·Р°С†РёРё Р·Р°РїСЂРѕСЃРѕРІ СЃРѕР·РґР°Р№С‚Рµ РёРЅРґРµРєСЃС‹:

```cypher
CREATE INDEX goal_id IF NOT EXISTS FOR (g:Goal) ON (g.id);
CREATE INDEX category_id IF NOT EXISTS FOR (c:Category) ON (c.id);
CREATE INDEX category_name IF NOT EXISTS FOR (c:Category) ON (c.name);
CREATE INDEX indicator_id IF NOT EXISTS FOR (i:Indicator) ON (i.id);
CREATE INDEX indicator_name IF NOT EXISTS FOR (i:Indicator) ON (i.name);
```

### Р’СЂРµРјСЏ РІС‹РїРѕР»РЅРµРЅРёСЏ

| Р—Р°РїСЂРѕСЃ | Р Р°Р·РјРµСЂ Р‘Р” | Р’СЂРµРјСЏ |
|--------|-----------|-------|
| get_criteria_by_category | 100 СѓР·Р»РѕРІ | ~5ms |
| get_all_categories_with_weights | 100 СѓР·Р»РѕРІ | ~3ms |
| get_all_hierarchy | 100 СѓР·Р»РѕРІ | ~10ms |
| search_criteria | 100 СѓР·Р»РѕРІ | ~15ms |

*РўРµСЃС‚С‹ РЅР° Р»РѕРєР°Р»СЊРЅРѕРј Neo4j 5.14, Р±РµР· РєСЌС€Р°*

---

## РљСЌС€РёСЂРѕРІР°РЅРёРµ

### LRU Cache

РСЃРїРѕР»СЊР·СѓРµС‚СЃСЏ `functools.lru_cache` РґР»СЏ РєСЌС€РёСЂРѕРІР°РЅРёСЏ СЂРµР·СѓР»СЊС‚Р°С‚РѕРІ:

```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader

loader = Neo4jOntologyLoader(mock=False, uri="bolt://localhost:7687")

# РџРµСЂРІС‹Р№ РІС‹Р·РѕРІ - Р·Р°РїСЂРѕСЃ Рє Р‘Р”
result1 = loader.get_criteria_cached("Financial")  # ~5ms

# Р’С‚РѕСЂРѕР№ РІС‹Р·РѕРІ - РёР· РєСЌС€Р°
result2 = loader.get_criteria_cached("Financial")  # ~0.01ms

# РћС‡РёСЃС‚РєР° РєСЌС€Р°
loader.clear_cache()
```

### РЎС‚СЂР°С‚РµРіРёСЏ РєСЌС€РёСЂРѕРІР°РЅРёСЏ

- **maxsize=128** - РјР°РєСЃРёРјСѓРј 128 РєСЌС€РёСЂРѕРІР°РЅРЅС‹С… Р·Р°РїСЂРѕСЃРѕРІ
- **LRU** - Least Recently Used, РІС‹С‚РµСЃРЅСЏРµС‚ СЃР°РјС‹Рµ СЃС‚Р°СЂС‹Рµ
- **Immutable returns** - `get_criteria_cached` РІРѕР·РІСЂР°С‰Р°РµС‚ `tuple` РґР»СЏ СЃРѕРІРјРµСЃС‚РёРјРѕСЃС‚Рё СЃ lru_cache

---

## РСЃРїРѕР»СЊР·РѕРІР°РЅРёРµ РІ РєРѕРґРµ

### 1. РњРѕРє-СЂРµР¶РёРј (РґР»СЏ С‚РµСЃС‚РѕРІ)

```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader

loader = Neo4jOntologyLoader(mock=True)
loader.load_ahp_hierarchy()

# РџРѕР»СѓС‡РёС‚СЊ РєСЂРёС‚РµСЂРёРё
financial = loader.get_criteria_by_category("Financial")
print(financial)  # ['NPV', 'IRR', 'Payback', 'ROI']
```

### 2. Р РµР°Р»СЊРЅРѕРµ РїРѕРґРєР»СЋС‡РµРЅРёРµ

```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader
from backend.modules.ontology.cypher_queries import CypherQueries

loader = Neo4jOntologyLoader(mock=False, uri="bolt://localhost:7687")

# Р’С‹РїРѕР»РЅРёС‚СЊ Р·Р°РїСЂРѕСЃ
query, params = CypherQueries.get_criteria_by_category("Financial")
results = loader.execute_query(query, params)

for row in results:
    print(f"{row['name']}: {row['weight']}")
```

### 3. РРЅС‚РµРіСЂР°С†РёСЏ СЃ AHP

```python
from backend.modules.ahp.calculator import AHP_Calculator
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader

# РРЅРёС†РёР°Р»РёР·Р°С†РёСЏ
loader = Neo4jOntologyLoader(mock=True)
loader.load_ahp_hierarchy()

calc = AHP_Calculator(use_ontology=True)
calc.initialize_from_ontology(loader)

# РўРµРїРµСЂСЊ AHP РёСЃРїРѕР»СЊР·СѓРµС‚ РєСЂРёС‚РµСЂРёРё РёР· Neo4j
# ...
```

---

## Р—Р°С‰РёС‚Р° РѕС‚ Cypher Injection

Р’СЃРµ Р·Р°РїСЂРѕСЃС‹ РёСЃРїРѕР»СЊР·СѓСЋС‚ **РїР°СЂР°РјРµС‚СЂРёР·Р°С†РёСЋ** РІРјРµСЃС‚Рѕ РєРѕРЅРєР°С‚РµРЅР°С†РёРё СЃС‚СЂРѕРє:

**РџР»РѕС…Рѕ (СѓСЏР·РІРёРјРѕ):**
```python
# РќР• Р”Р•Р›РђРўР¬ РўРђРљ!
query = f"MATCH (c:Category {{name: '{category}'}}) RETURN c"
```

**РҐРѕСЂРѕС€Рѕ (Р±РµР·РѕРїР°СЃРЅРѕ):**
```python
query = "MATCH (c:Category {name: $category}) RETURN c"
params = {"category": category}
```

РџР°СЂР°РјРµС‚СЂС‹ РїРµСЂРµРґР°СЋС‚СЃСЏ РѕС‚РґРµР»СЊРЅРѕ РѕС‚ Р·Р°РїСЂРѕСЃР°, Neo4j РґСЂР°Р№РІРµСЂ СЌРєСЂР°РЅРёСЂСѓРµС‚ РёС… Р°РІС‚РѕРјР°С‚РёС‡РµСЃРєРё.

---

## Troubleshooting

### Neo4j РЅРµ РїРѕРґРєР»СЋС‡Р°РµС‚СЃСЏ

```python
# РџСЂРѕРІРµСЂСЊС‚Рµ С‡С‚Рѕ Neo4j Р·Р°РїСѓС‰РµРЅ
docker ps | grep neo4j

# РџСЂРѕРІРµСЂСЊС‚Рµ URI
# РџСЂР°РІРёР»СЊРЅРѕ: bolt://localhost:7687
# РќРµРїСЂР°РІРёР»СЊРЅРѕ: http://localhost:7474
```

### РџСѓСЃС‚С‹Рµ СЂРµР·СѓР»СЊС‚Р°С‚С‹

```python
# РЈР±РµРґРёС‚РµСЃСЊ С‡С‚Рѕ РёРµСЂР°СЂС…РёСЏ Р·Р°РіСЂСѓР¶РµРЅР°
loader = Neo4jOntologyLoader(mock=False, uri="...")
result = loader.load_ahp_hierarchy()
print(result)  # Р”РѕР»Р¶РЅРѕ Р±С‹С‚СЊ True
```

### РљСЌС€ РЅРµ СЂР°Р±РѕС‚Р°РµС‚

```python
# get_criteria_cached РІРѕР·РІСЂР°С‰Р°РµС‚ tuple, РЅРµ list
result = loader.get_criteria_cached("Financial")
print(type(result))  # <class 'tuple'>

# Р”Р»СЏ list РёСЃРїРѕР»СЊР·СѓР№С‚Рµ:
result_list = list(result)
```

---

## РЎРј. С‚Р°РєР¶Рµ

- [DEPENDENCIES.md](DEPENDENCIES.md) - РЈСЃС‚Р°РЅРѕРІРєР° Neo4j Рё Р·Р°РІРёСЃРёРјРѕСЃС‚РµР№
- [backend/core/ontology_config.py](../core/ontology_config.py) - OWL-РєРѕРЅС„РёРі РёРµСЂР°СЂС…РёРё
- [backend/modules/ontology/neo4j_loader.py](../modules/ontology/neo4j_loader.py) - Р—Р°РіСЂСѓР·С‡РёРє
- [backend/tests/test_cypher_queries.py](../tests/test_cypher_queries.py) - РўРµСЃС‚С‹

---

**Р’РµСЂСЃРёСЏ:** 1.0  
**Р”Р°С‚Р°:** 2025-11-18  
**РђРІС‚РѕСЂ:** Architect Agent
