"""Поиск весов в библиотеке по фактическим данным участка."""

from typing import Dict, Optional, Any
import logging

log = logging.getLogger("weights_matcher")


class WeightsMatcher:
    """
    Находит веса для социальных объектов по расстояниям до них.

    Преобразует физические расстояния в категории доступности
    и находит соответствующие веса в библиотеке.
    """

    # Скорость ходьбы пешком (м/мин) - стандарт градостроительства
    WALKING_SPEED_M_PER_MIN = 80

    # Mapping критериев из plot_data → критерии в библиотеке
    CRITERION_MAPPING = {
        "school": "образование",
        "clinic": "медицина",
        "sport": "спорт",
        "retail": "торговля",
        "office": "занятость"
    }

    # Mapping критериев библиотеки → ключи F_соц
    FSOC_MAPPING = {
        "образование": "education",
        "медицина": "medical",
        "спорт": "sport",
        "торговля": "retail_msp",
        "занятость": "jobs"
    }

    def __init__(self, repository: Optional[Any] = None) -> None:
        """
        Инициализация matcher.

        Args:
            repository: OntologyRepository для доступа к Neo4j
        """
        from backend.modules.ontology.weights_library import WeightsLibrary

        self.repository = repository
        self.library = WeightsLibrary(repository)

        # Загрузить дефолтные веса
        self.library._weights = self.library._get_default_weights_structure()

    def match_infrastructure_weights(self, plot_data: Dict[str, int]) -> Dict[str, float]:
        """
        Находит веса для социальных объектов по расстояниям.

        Args:
            plot_data: {
                "school_distance_m": 800,    # метры до школы
                "clinic_distance_m": 1500,   # метры до поликлиники
                "sport_distance_m": 2000,    # метры до спорта
                "retail_distance_m": 500,    # метры до торговли
                "office_distance_m": 1200    # метры до офисов
            }

        Returns:
            {
                "education": 0.499386,  # вес из библиотеки
                "medical": 0.258325,
                "sport": 0.133971,
                "retail_msp": 0.045044,
                "jobs": 0.063274
            }
        """
        weights = {}

        for key_suffix, criterion_ru in self.CRITERION_MAPPING.items():
            distance_key = f"{key_suffix}_distance_m"

            # Получить расстояние
            distance_m = plot_data.get(distance_key)
            if distance_m is None:
                log.warning(f"Missing distance for {key_suffix}, using default")
                # Дефолтные расстояния
                defaults = {
                    "school": 800,
                    "clinic": 1500,
                    "sport": 2000,
                    "retail": 500,
                    "office": 1200
                }
                distance_m = defaults.get(key_suffix, 1000)

            # Преобразовать в категорию доступности
            accessibility_cat = self._meters_to_accessibility(distance_m)

            # Получить вес из библиотеки
            weight = self._get_weight_from_library(
                category="location",
                subcategory="окружение",
                level3="позитивное",
                accessibility=accessibility_cat,
                criterion=criterion_ru
            )

            if weight is None:
                log.warning(
                    f"Weight not found for {criterion_ru}/{accessibility_cat}, using default"
                )
                # Fallback на дефолт
                weight = self._get_default_weight(criterion_ru)

            # Конвертировать в ключ F_соц
            fsoc_key = self.FSOC_MAPPING.get(criterion_ru, criterion_ru)
            weights[fsoc_key] = weight

        return weights

    def _meters_to_accessibility(self, distance_m: int) -> str:
        """
        Преобразует расстояние в метрах в категорию пешей доступности.

        Args:
            distance_m: Расстояние в метрах

        Returns:
            "до_5_мин_пешей" | "до_10_мин_пешей" | "более_15_мин_пешей"
        """
        minutes = distance_m / self.WALKING_SPEED_M_PER_MIN

        if minutes <= 5:
            return "до_5_мин_пешей"
        elif minutes <= 10:
            return "до_10_мин_пешей"
        else:
            return "более_15_мин_пешей"

    def _get_weight_from_library(
        self,
        category: str,
        subcategory: str,
        level3: str,
        accessibility: str,
        criterion: str
    ) -> Optional[float]:
        """
        Получает вес из библиотеки (Neo4j или in-memory).

        Приоритет:
        1. Neo4j (если доступна)
        2. In-memory библиотека

        Returns:
            Вес или None если не найден
        """
        # 1. Попытка из Neo4j
        if self.repository and self.repository.is_available():
            weight = self.repository.get_weight_from_library(
                category=category,
                subcategory=subcategory,
                accessibility=accessibility,
                criterion=criterion
            )
            if weight is not None:
                return weight

        # 2. Из in-memory библиотеки
        try:
            weights = self.library._weights

            # Навигация: location -> окружение -> позитивное -> до_5_мин_пешей -> образование
            if category in weights:
                weights = weights[category]
            else:
                return None

            if subcategory in weights:
                weights = weights[subcategory]
            else:
                return None

            if level3 in weights:
                weights = weights[level3]
            else:
                return None

            if accessibility in weights:
                weights = weights[accessibility]
            else:
                return None

            if criterion in weights:
                return weights[criterion]

        except (KeyError, TypeError) as e:
            log.debug(f"Weight not found in library: {e}")

        return None

    def _get_default_weight(self, criterion_ru: str) -> float:
        """
        Возвращает дефолтный вес если не найден в библиотеке.

        Args:
            criterion_ru: Название критерия на русском

        Returns:
            Дефолтный вес
        """
        defaults = {
            "образование": 0.25,
            "медицина": 0.15,
            "спорт": 0.15,
            "торговля": 0.20,
            "занятость": 0.25
        }
        return defaults.get(criterion_ru, 0.20)

