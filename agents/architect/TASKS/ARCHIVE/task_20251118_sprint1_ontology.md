# Task 2025-11-18 — Sprint 1: Онтология и Neo4j (1.1)

## Summary

Разработать конфигурацию OWL-онтологии для иерархии критериев метода аналитических иерархий (МАИ). Создать структуру классов и отношений, которая будет загружена в Neo4j для хранения и оптимизации запросов.

## Analysis

**Текущее состояние:**
- Онтология хранится в JSON (`app/ontology/storage.json`)
- МАИ реализован в `backend/modules/ahp/calculator.py` с жестко закодированной иерархией
- Нет интеграции с Neo4j

**Проблемы:**
1. Иерархия МАИ не структурирована как семантический граф
2. Нет OWL-определений классов (Property, Criteria, Infrastructure, Social Effects)
3. Отношения между критериями хранятся в памяти, не в БД
4. Нет возможности динамически обновлять/расширять иерархию

**Требования из диссертации:**
- 4 уровня иерархии: Goal → Categories → Criteria → Indicators
- Категории: Financial, Infrastructure, Social, Environmental
- Связь с параметрами проекта (area, population, infrastructure types)

## Actions

### 1. Создать `backend/core/ontology_config.py`
Определить OWL-классы и отношения:
```python
from enum import Enum
from typing import List, Dict

class CriteriaCategory(str, Enum):
    FINANCIAL = "Financial"
    INFRASTRUCTURE = "Infrastructure"
    SOCIAL = "Social"
    ENVIRONMENTAL = "Environmental"

class OWLClasses:
    """OWL-классы для МАИ иерархии."""
    
    GOAL = {
        "id": "ahp:Goal",
        "label": "Инвестиционная привлекательность проекта КРТ",
        "description": "Цель оценки",
    }
    
    CATEGORIES = {
        "Financial": {
            "id": "ahp:Financial",
            "label": "Финансовая эффективность",
            "weight": 0.25,
            "indicators": ["NPV", "IRR", "Payback", "ROI"]
        },
        "Infrastructure": {
            "id": "ahp:Infrastructure",
            "label": "Обеспеченность инфраструктурой",
            "weight": 0.25,
            "indicators": ["DOE_coverage", "School_coverage", "Clinic_coverage", "FOK_coverage"]
        },
        "Social": {
            "id": "ahp:Social",
            "label": "Социальные эффекты",
            "weight": 0.25,
            "indicators": ["Employment", "Public_spaces", "Accessibility", "Community"]
        },
        "Environmental": {
            "id": "ahp:Environmental",
            "label": "Экологичность",
            "weight": 0.25,
            "indicators": ["Green_area_ratio", "Transport_emission", "Waste_management"]
        }
    }

class AHPHierarchy:
    """Структура иерархии МАИ для Neo4j."""
    
    @staticmethod
    def get_hierarchy() -> Dict:
        """Возвращает полную иерархию для загрузки в Neo4j."""
        return {
            "root": OWLClasses.GOAL,
            "categories": OWLClasses.CATEGORIES,
            "relations": [
                {"from": "ahp:Goal", "to": "ahp:Financial", "type": "hasCategory"},
                {"from": "ahp:Goal", "to": "ahp:Infrastructure", "type": "hasCategory"},
                {"from": "ahp:Goal", "to": "ahp:Social", "type": "hasCategory"},
                {"from": "ahp:Goal", "to": "ahp:Environmental", "type": "hasCategory"},
            ]
        }
```

### 2. Обновить `backend/core/config.py`
Добавить конфиг для Neo4j:
```python
class Neo4jConfig:
    ENABLED: bool = os.getenv("NEO4J_ENABLED", "false").lower() == "true"
    URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    DATABASE: str = os.getenv("NEO4J_DATABASE", "neo4j")
```

### 3. Создать `backend/modules/ontology/neo4j_loader.py`
Загрузчик иерархии МАИ в Neo4j (с мок-подключением для тестов):
```python
from typing import Optional, Dict
from backend.core.ontology_config import AHPHierarchy

class Neo4jOntologyLoader:
    """Загрузчик OWL-онтологии в Neo4j."""
    
    def __init__(self, mock: bool = False):
        self.mock = mock
        self.hierarchy = AHPHierarchy.get_hierarchy()
        if not mock:
            # реальное подключение к Neo4j
            pass
    
    def load_ahp_hierarchy(self) -> bool:
        """Загружает иерархию МАИ."""
        if self.mock:
            # для тестов
            return True
        # реальная загрузка в Neo4j
        pass
    
    def get_criteria_by_category(self, category: str) -> List[Dict]:
        """Возвращает критерии по категории."""
        return self.hierarchy["categories"].get(category, {}).get("indicators", [])
```

### 4. Обновить тест `backend/tests/test_ahp.py`
Добавить проверку интеграции с мок Neo4j:
```python
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader

def test_ahp_hierarchy_loaded():
    loader = Neo4jOntologyLoader(mock=True)
    assert loader.load_ahp_hierarchy() == True
    
def test_get_criteria_by_category():
    loader = Neo4jOntologyLoader(mock=True)
    criteria = loader.get_criteria_by_category("Financial")
    assert "NPV" in criteria
    assert len(criteria) > 0
```

## Output

После выполнения исполнителем отчёт в `agents/executor/REPORTS/report_20251118_sprint1_ontology.md` должен содержать:

- ✅ Создан `backend/core/ontology_config.py` с OWL-классами
- ✅ Обновлен `backend/core/config.py` с Neo4j конфигом
- ✅ Создан `backend/modules/ontology/neo4j_loader.py` с загрузчиком
- ✅ Обновлены тесты в `backend/tests/test_ahp.py`
- ✅ `read_lints` — ошибок нет
- ✅ Мок-соединение к Neo4j работает

**Дальше:** Задача 1.2 — Создать Cypher-запросы для оптимизации поиска критериев

