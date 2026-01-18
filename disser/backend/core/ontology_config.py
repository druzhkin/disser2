"""
OWL-конфигурация и иерархия МАИ для Neo4j

Модуль определяет семантическую структуру критериев оценки инвестиционной
привлекательности проектов коммерческого развития территории.
"""

from enum import Enum
from typing import Dict, List
from dataclasses import dataclass


class CriteriaCategory(str, Enum):
    """Категории критериев в иерархии МАИ."""
    
    FINANCIAL = "Financial"
    INFRASTRUCTURE = "Infrastructure"
    SOCIAL = "Social"
    ENVIRONMENTAL = "Environmental"


@dataclass
class OWLClass:
    """OWL-класс с метаданными."""
    
    id: str
    label: str
    description: str = ""


class OWLClasses:
    """OWL-классы для иерархии МАИ."""
    
    GOAL = OWLClass(
        id="ahp:Goal",
        label="Инвестиционная привлекательность проекта КРТ",
        description="Цель оценки инвестпривлекательности"
    )
    
    CATEGORIES = {
        "Financial": OWLClass(
            id="ahp:Financial",
            label="Финансовая эффективность",
            description="Показатели финансовой эффективности проекта"
        ),
        "Infrastructure": OWLClass(
            id="ahp:Infrastructure",
            label="Обеспеченность инфраструктурой",
            description="Уровень обеспеченности необходимой инфраструктурой"
        ),
        "Social": OWLClass(
            id="ahp:Social",
            label="Социальные эффекты",
            description="Социальные эффекты от реализации проекта"
        ),
        "Environmental": OWLClass(
            id="ahp:Environmental",
            label="Экологичность",
            description="Экологические показатели проекта"
        )
    }
    
    INDICATORS = {
        "Financial": [
            "NPV",
            "IRR",
            "Payback",
            "ROI"
        ],
        "Infrastructure": [
            "DOE_coverage",
            "School_coverage",
            "Clinic_coverage",
            "FOK_coverage"
        ],
        "Social": [
            "Employment",
            "Public_spaces",
            "Accessibility",
            "Community"
        ],
        "Environmental": [
            "Green_area_ratio",
            "Transport_emission",
            "Waste_management"
        ]
    }


class AHPHierarchy:
    """Структура иерархии МАИ для Neo4j хранилища."""
    
    # Веса категорий (уровень иерархии 2)
    CATEGORY_WEIGHTS = {
        "Financial": 0.25,
        "Infrastructure": 0.25,
        "Social": 0.25,
        "Environmental": 0.25
    }
    
    # 4 уровня иерархии: Goal → Categories → Indicators → Values
    HIERARCHY_LEVELS = ["Goal", "Category", "Indicator", "Value"]
    
    @staticmethod
    def get_hierarchy() -> Dict:
        """
        Возвращает полную иерархию для загрузки в Neo4j.
        
        Returns:
            Dict с ключами: root, categories, indicators, relations
        """
        relations: List[Dict] = []
        
        # Отношения Goal → Categories
        for cat_name in OWLClasses.CATEGORIES.keys():
            relations.append({
                "from": OWLClasses.GOAL.id,
                "to": OWLClasses.CATEGORIES[cat_name].id,
                "type": "hasCategory",
                "weight": AHPHierarchy.CATEGORY_WEIGHTS[cat_name]
            })
        
        return {
            "root": {
                "id": OWLClasses.GOAL.id,
                "label": OWLClasses.GOAL.label,
                "description": OWLClasses.GOAL.description
            },
            "categories": {
                cat_name: {
                    "id": cls.id,
                    "label": cls.label,
                    "description": cls.description,
                    "weight": AHPHierarchy.CATEGORY_WEIGHTS[cat_name],
                    "indicators": OWLClasses.INDICATORS[cat_name]
                }
                for cat_name, cls in OWLClasses.CATEGORIES.items()
            },
            "relations": relations
        }
    
    @staticmethod
    def get_criteria_by_category(category: str) -> List[str]:
        """
        Возвращает индикаторы по категории.
        
        Args:
            category: Название категории
            
        Returns:
            Список индикаторов
        """
        return OWLClasses.INDICATORS.get(category, [])
    
    @staticmethod
    def get_all_criteria() -> Dict[str, List[str]]:
        """
        Возвращает все индикаторы по категориям.
        
        Returns:
            Dict с категориями и их индикаторами
        """
        return OWLClasses.INDICATORS.copy()

