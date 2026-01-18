# Task 2025-11-18: Sprint 1.3 — API endpoint для AHP с Neo4j

## Summary

Создать FastAPI endpoint `/api/ahp/calculate-from-ontology` для расчёта индекса участка методом МАИ с использованием критериев из Neo4j онтологии. Endpoint должен принимать веса пользователя, загружать иерархию критериев из Neo4j и возвращать результат расчёта.

## Analysis

### Проблема

1. Текущий `/api/ahp` использует хардкод критерии (5 фиксированных)
2. Нет интеграции с Neo4j онтологией на уровне API
3. Пользователь не может выбирать категории критериев динамически
4. Связь задач 1.1 и 1.2 не замкнута на API-слой

### Почему это критично

- **Диссертация:** Требуется демонстрация работы МАИ с онтологией через API
- **Гибкость:** Админ должен иметь возможность добавлять критерии через Neo4j без изменения кода
- **Архитектура:** API должен быть фасадом для всех модулей (Neo4j + AHP + Finance)

### Текущая структура API

```
/api/ahp/calculate          - расчёт по хардкод критериям
/api/ahp/matrix-check       - проверка согласованности матрицы
```

**Нужно добавить:**
```
/api/ahp/calculate-from-ontology  - расчёт с критериями из Neo4j
/api/ahp/categories               - список категорий из Neo4j
/api/ahp/criteria/{category}      - список критериев категории
```

## Actions

### 1. Обновить `backend/api/routes_ahp.py`

**Добавить 3 новых endpoint:**

#### 1.1. GET `/api/ahp/categories`

Возвращает список всех категорий критериев из Neo4j.

**Response:**
```json
{
  "categories": [
    {"name": "Financial", "weight": 0.25, "description": "Финансовые показатели"},
    {"name": "Infrastructure", "weight": 0.25, "description": "Инфраструктура"},
    {"name": "Social", "weight": 0.25, "description": "Социальные эффекты"},
    {"name": "Environmental", "weight": 0.25, "description": "Экология"}
  ]
}
```

#### 1.2. GET `/api/ahp/criteria/{category}`

Возвращает критерии заданной категории.

**Path parameter:**
- `category` - название категории (Financial, Infrastructure, Social, Environmental)

**Response:**
```json
{
  "category": "Financial",
  "criteria": [
    {"id": "NPV", "name": "NPV", "weight": 0.25, "description": "Чистая приведённая стоимость"},
    {"id": "IRR", "name": "IRR", "weight": 0.25, "description": "Внутренняя норма доходности"},
    {"id": "Payback", "name": "Payback", "weight": 0.25, "description": "Срок окупаемости"},
    {"id": "ROI", "name": "ROI", "weight": 0.25, "description": "Рентабельность инвестиций"}
  ]
}
```

#### 1.3. POST `/api/ahp/calculate-from-ontology`

Расчёт индекса участка с критериями из Neo4j.

**Request body:**
```json
{
  "weights": {
    "Financial": 0.3,
    "Infrastructure": 0.25,
    "Social": 0.25,
    "Environmental": 0.2
  },
  "projectData": {
    "NPV": 150.5,
    "IRR": 0.18,
    "DOE_coverage": 0.95,
    "School_coverage": 0.87,
    "Employment": 1200,
    "Green_area_ratio": 0.35
  }
}
```

**Response:**
```json
{
  "siteIndex": 0.78,
  "categoryScores": {
    "Financial": 0.85,
    "Infrastructure": 0.72,
    "Social": 0.68,
    "Environmental": 0.81
  },
  "criteriaScores": {
    "NPV": 0.9,
    "IRR": 0.8,
    "DOE_coverage": 0.95,
    "School_coverage": 0.87
  },
  "consistencyRatio": 0.05,
  "isConsistent": true
}
```

### 2. Создать `backend/models/ahp_ontology.py`

Pydantic-модели для новых endpoint:

```python
class CategoryInfo(BaseModel):
    name: str
    weight: float
    description: str

class CategoriesResponse(BaseModel):
    categories: List[CategoryInfo]

class CriteriaInfo(BaseModel):
    id: str
    name: str
    weight: float
    description: str

class CriteriaResponse(BaseModel):
    category: str
    criteria: List[CriteriaInfo]

class OntologyAHPRequest(BaseModel):
    weights: Dict[str, float]  # {category: weight}
    projectData: Dict[str, float]  # {criterion_id: value}

class OntologyAHPResponse(BaseModel):
    siteIndex: float
    categoryScores: Dict[str, float]
    criteriaScores: Dict[str, float]
    consistencyRatio: float
    isConsistent: bool
```

### 3. Создать `backend/modules/ahp/ontology_facade.py`

Фасад для интеграции AHP с Neo4j:

```python
class AHPOntologyFacade:
    def __init__(self, loader: Neo4jOntologyLoader):
        """Инициализировать фасад."""
        self.loader = loader
        self.calculator = AHP_Calculator(use_ontology=True)
        self.calculator.initialize_from_ontology(loader)
    
    def get_categories(self) -> List[Dict]:
        """Получить все категории."""
        pass
    
    def get_criteria(self, category: str) -> List[Dict]:
        """Получить критерии категории."""
        pass
    
    def calculate_site_index(
        self, 
        category_weights: Dict[str, float], 
        project_data: Dict[str, float]
    ) -> Dict:
        """Расчёт индекса участка."""
        pass
```

### 4. Обновить `backend/core/config.py`

Добавить переключатель использования Neo4j:

```python
class Config:
    # ... existing ...
    
    # AHP Configuration
    USE_NEO4J_FOR_AHP: bool = os.getenv("USE_NEO4J_FOR_AHP", "false").lower() == "true"
```

Если `USE_NEO4J_FOR_AHP=false`, API использует хардкод критерии (fallback).

### 5. Написать тесты `backend/tests/test_ahp_api_ontology.py`

**Минимум 6 тестов:**

1. `test_get_categories()` — GET /api/ahp/categories возвращает 4 категории
2. `test_get_criteria_financial()` — GET /api/ahp/criteria/Financial возвращает критерии
3. `test_get_criteria_unknown_category()` — GET /api/ahp/criteria/Unknown → 404
4. `test_calculate_from_ontology_success()` — POST /api/ahp/calculate-from-ontology → 200
5. `test_calculate_from_ontology_invalid_weights()` — невалидные веса → 422
6. `test_fallback_to_hardcoded_when_neo4j_disabled()` — fallback при USE_NEO4J_FOR_AHP=false

**Все тесты с мок Neo4j** (mock=True).

### 6. Документация `backend/docs/AHP_API.md`

Описать:
- Все 3 новых endpoint с примерами curl
- Различие между `/api/ahp/calculate` и `/api/ahp/calculate-from-ontology`
- Env-переменная `USE_NEO4J_FOR_AHP`
- Примеры запросов/ответов
- Код ошибок (404, 422, 500)

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251118_sprint1_api.md`

**В отчёте должны быть:**

1. ✅ Статус выполнения каждого действия
2. ✅ Код всех новых файлов
3. ✅ Примеры curl для всех endpoint
4. ✅ Результаты linting (no errors)
5. ✅ Тесты структура (не запускать pytest)
6. ✅ Архитектурные решения (фасад vs прямой вызов)
7. ✅ Связь с задачами 1.1 и 1.2
8. ✅ Следующие шаги (задача 1.4 — Frontend интеграция)

---

## Constraints

- **Max files:** 4 файла (routes_ahp.py, ahp_ontology.py, ontology_facade.py, test_ahp_api_ontology.py)
- **Mock Neo4j:** Все тесты с mock=True
- **No DB run:** Не запускать реальный Neo4j
- **No pytest run:** Только структура тестов
- **Imports:** `from backend.modules.ontology import Neo4jOntologyLoader`
- **Type hints:** Везде обязательны
- **Error handling:** 404 для несуществующих категорий, 422 для невалидных данных

---

## Acceptance Criteria

- [ ] 3 новых endpoint в `routes_ahp.py`
- [ ] Pydantic-модели в `ahp_ontology.py`
- [ ] Фасад `AHPOntologyFacade` создан
- [ ] 6 тестов в `test_ahp_api_ontology.py`
- [ ] Документация `AHP_API.md` с примерами curl
- [ ] Env-переменная `USE_NEO4J_FOR_AHP` в config
- [ ] Fallback на хардкод критерии работает
- [ ] Нет linting-ошибок
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-19 (завтра)

---

## Dependencies

**Блокируется задачами:**
- ✅ 1.1 - OWL-онтология (завершена)
- ✅ 1.2 - Cypher-запросы (завершена)

**Блокирует задачи:**
- 1.4 - Frontend интеграция с Neo4j АНП

---

**Приоритет:** P0 (критический путь Sprint 1)

**Сложность:** Medium (3-4 часа работы)


















