"""Расчет весов для функции F_соц из МАИ с интеграцией онтологии."""

from typing import Dict, List, Optional, Any
import logging
from backend.models.ahp import AHPResult

log = logging.getLogger("ahp_weights")


class AHPWeightsCalculator:
    """Расчет весов для функции F_соц из МАИ.

    Формула: w_i = distance^(-1) × object_weight
    """

    # Показатели удаленности (минуты) — из диссертации
    DISTANCE_WEIGHTS = {
        "education": 5,      # ДОУ, СОШ — 5 мин
        "medical": 10,       # Поликлиники — 10 мин
        "sport": 15,         # ФОК — 15 мин
        "retail_msp": 10,    # Ритейл МСП — 10 мин
        "jobs": 15,          # Офисы — 15 мин
    }

    def __init__(self, use_neo4j: bool = False) -> None:
        """
        Инициализация калькулятора весов.

        Args:
            use_neo4j: Если True, пытается загрузить веса из Neo4j онтологии
        """
        self.use_neo4j = use_neo4j
        self._repository: Optional[Any] = None
        self._hierarchy: Optional[List[Dict[str, Any]]] = None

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

    def calculate_weights(self, ahp_result: AHPResult) -> Dict[str, float]:
        """
        Расчет весов для F_соц из результатов МАИ.

        Args:
            ahp_result: Результат расчета МАИ с весами критериев

        Returns:
            Словарь весов для каждого показателя F_соц

        Raises:
            ValueError: Если ahp_result некорректен
        """
        # Извлечь веса объектов из МАИ
        object_weights = self._extract_object_weights(ahp_result)

        # Рассчитать веса с учетом удаленности
        raw_weights: Dict[str, float] = {}
        for criterion in self.DISTANCE_WEIGHTS:
            distance = self.DISTANCE_WEIGHTS[criterion]
            object_weight = object_weights.get(criterion, 0.2)

            # Формула: w_i = distance^(-1) × object_weight
            raw_weights[criterion] = (1.0 / distance) * object_weight

        # Нормализовать (сумма = 1)
        total = sum(raw_weights.values())
        if total == 0:
            # Fallback: равные веса
            return {k: 1.0 / len(raw_weights) for k in raw_weights}

        normalized_weights = {k: v / total for k, v in raw_weights.items()}

        return normalized_weights

    def _extract_object_weights(self, ahp_result: AHPResult) -> Dict[str, float]:
        """
        Извлечь веса объектов из результатов МАИ.

        Mapping критериев МАИ → показатели F_соц:
        - socialInfra → education (40%), medical (30%), sport (30%)
        - economics → retail_msp (40%), jobs (60%)
        """
        criteria_scores = ahp_result.criteriaScores

        # Веса из МАИ
        social_infra_weight = criteria_scores.get("socialInfra", 0.3)
        economics_weight = criteria_scores.get("economics", 0.3)

        # Распределение по объектам
        object_weights = {
            "education": social_infra_weight * 0.4,
            "medical": social_infra_weight * 0.3,
            "sport": social_infra_weight * 0.3,
            "retail_msp": economics_weight * 0.4,
            "jobs": economics_weight * 0.6,
        }

        return object_weights

    def get_weights_from_ontology(self) -> Dict[str, float]:
        """
        Загрузить веса из Neo4j онтологии.

        Returns:
            Словарь весов из онтологии или пустой словарь если недоступна
        """
        if not self.use_neo4j or self.repository is None:
            return {}

        try:
            if not self.repository.is_available():
                return {}

            weights = self.repository.get_criteria_weights()
            if weights:
                log.info(f"Loaded {len(weights)} weights from Neo4j ontology")
                return weights
        except Exception as e:
            log.warning(f"Failed to load weights from ontology: {e}")

        return {}

    def get_criteria_hierarchy(self) -> List[Dict[str, Any]]:
        """
        Получить иерархию критериев из Neo4j онтологии.

        Returns:
            Список критериев с иерархией
        """
        if self._hierarchy is not None:
            return self._hierarchy

        if not self.use_neo4j or self.repository is None:
            return []

        try:
            if not self.repository.is_available():
                return []

            self._hierarchy = self.repository.load_criteria_hierarchy()
            if self._hierarchy:
                log.info(f"Loaded criteria hierarchy from Neo4j")
                return self._hierarchy
        except Exception as e:
            log.warning(f"Failed to load criteria hierarchy: {e}")

        return []

    @staticmethod
    def get_default_weights() -> Dict[str, float]:
        """
        Веса по умолчанию (fallback, если МАИ недоступен).

        Returns:
            Словарь весов с равномерным распределением
        """
        return {
            "education": 0.25,
            "medical": 0.15,
            "sport": 0.15,
            "retail_msp": 0.20,
            "jobs": 0.25,
        }


