"""Расчет весов для функции F_соц из МАИ с интеграцией онтологии."""

from typing import Dict, List, Optional, Any
import logging
from backend.models.ahp import AHPResult

log = logging.getLogger("ahp_weights")


class AHPWeightsCalculator:
    """
    Расчет весов для функции F_соц из МАИ.

    Формула из диссертации (стр. 3, формула 2.19):
    w_i = distance^(-1) × object_weight

    где:
    - distance: удаленность в минутах пешей доступности
    - object_weight: вес из библиотеки онтологии
    """

    # Скорость ходьбы пешком (м/мин) — стандарт градостроительства
    WALKING_SPEED_M_PER_MIN = 80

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

    def calculate_weights(
        self,
        plot_infrastructure: Dict[str, int],
        use_library: bool = True
    ) -> Dict[str, float]:
        """
        Рассчитывает веса для F_соц по формуле из диссертации.

        Формула: w_i = distance^(-1) × object_weight

        Args:
            plot_infrastructure: {
                "school_distance_m": 800,      # метры до школы
                "clinic_distance_m": 1500,     # метры до поликлиники
                "sport_distance_m": 2000,      # метры до спорта
                "retail_distance_m": 500,      # метры до торговли
                "office_distance_m": 1200      # метры до офисов
            }
            use_library: Использовать библиотеку весов из Neo4j/Excel

        Returns:
            {
                "education": 0.0998772,  # (1/5) × 0.499386
                "medical": 0.0258325,    # (1/10) × 0.258325
                "sport": 0.00893140,     # (1/15) × 0.133971
                "retail_msp": ...,
                "jobs": ...
            }
        """
        # 1. Получить веса объектов из библиотеки онтологии
        if use_library:
            try:
                from backend.modules.ontology.weights_matcher import WeightsMatcher

                matcher = WeightsMatcher(self.repository if self.use_neo4j else None)
                object_weights = matcher.match_infrastructure_weights(plot_infrastructure)

                log.info(f"Using weights from ontology library: {object_weights}")
            except Exception as e:
                log.warning(f"Failed to load weights from library: {e}. Using defaults.")
                object_weights = self.get_default_weights()
        else:
            object_weights = self.get_default_weights()
            log.info("Using default weights (library disabled)")

        # 2. Получить показатели удаленности в минутах
        distance_minutes = {}
        for key, criterion in [
            ("school_distance_m", "education"),
            ("clinic_distance_m", "medical"),
            ("sport_distance_m", "sport"),
            ("retail_distance_m", "retail_msp"),
            ("office_distance_m", "jobs")
        ]:
            distance_m = plot_infrastructure.get(key, self._get_default_distance(key))
            distance_minutes[criterion] = distance_m / self.WALKING_SPEED_M_PER_MIN

        # 3. Применить формулу из диссертации: w_i = distance^(-1) × object_weight
        final_weights = {}
        for criterion, object_weight in object_weights.items():
            distance_min = distance_minutes.get(criterion, 10.0)

            if distance_min <= 0:
                log.warning(f"Invalid distance for {criterion}: {distance_min}. Using 10 min.")
                distance_min = 10.0

            # Формула из диссертации (стр. 3, формула 2.19)
            final_weights[criterion] = (1.0 / distance_min) * object_weight

        # 4. Нормализация (сумма = 1.0)
        total = sum(final_weights.values())
        if total > 0:
            final_weights = {k: v / total for k, v in final_weights.items()}
            log.info(f"Normalized weights (sum={sum(final_weights.values()):.6f}): {final_weights}")
        else:
            # Fallback: равные веса
            log.warning("Total weight is 0. Using equal weights.")
            final_weights = {k: 1.0 / len(object_weights) for k in object_weights.keys()}

        return final_weights

    def _get_default_distance(self, key: str) -> int:
        """
        Возвращает дефолтное расстояние в метрах для критерия.

        Args:
            key: Ключ расстояния (school_distance_m, etc.)

        Returns:
            Расстояние в метрах
        """
        defaults = {
            "school_distance_m": 800,    # 10 мин пешей
            "clinic_distance_m": 1500,   # ~19 мин пешей
            "sport_distance_m": 2000,    # 25 мин пешей
            "retail_distance_m": 500,    # ~6 мин пешей
            "office_distance_m": 1200    # 15 мин пешей
        }
        return defaults.get(key, 1000)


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


