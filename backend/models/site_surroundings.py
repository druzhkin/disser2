"""
Модели данных для оценки окружения участка КРТ.

Используется для оптимизации и расчета инвестиционной привлекательности.
"""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class SurroundingCategory:
    """Категория объектов окружения."""

    education: float = 0.5  # Образование
    medical: float = 0.3  # Медицина
    sport: float = 0.1  # Спорт
    retail: float = 0.0  # Торговля
    jobs: float = 0.1  # Рабочие места

    def to_dict(self) -> Dict[str, float]:
        """Конвертация в словарь."""
        return {
            "education": self.education,
            "medical": self.medical,
            "sport": self.sport,
            "retail": self.retail,
            "jobs": self.jobs,
        }


@dataclass
class SurroundingAvailability:
    """Отметки о наличии объектов в окружении."""

    education: bool = True  # Образование есть
    medical: bool = True  # Медицина есть
    sport: bool = True  # Спорт есть
    retail: bool = True  # Торговля есть
    jobs: bool = True  # Рабочие места есть

    def to_dict(self) -> Dict[str, bool]:
        """Конвертация в словарь."""
        return {
            "education": self.education,
            "medical": self.medical,
            "sport": self.sport,
            "retail": self.retail,
            "jobs": self.jobs,
        }


@dataclass
class DistanceZone:
    """Зона удаленности объектов."""

    name: str  # Название зоны
    weight: float  # Вес зоны (параметр ЗУ)
    score: float  # Балл оценки
    categories: SurroundingCategory  # Веса категорий
    availability: SurroundingAvailability  # Отметки о наличии

    def calculate_weighted_score(self) -> float:
        """
        Рассчитать взвешенный балл с учетом наличия.

        Returns:
            Взвешенный балл зоны
        """
        total = 0.0

        if self.availability.education:
            total += self.categories.education

        if self.availability.medical:
            total += self.categories.medical

        if self.availability.sport:
            total += self.categories.sport

        if self.availability.retail:
            total += self.categories.retail

        if self.availability.jobs:
            total += self.categories.jobs

        return total * self.weight

    def to_dict(self) -> Dict:
        """Конвертация в словарь."""
        return {
            "name": self.name,
            "weight": self.weight,
            "score": self.score,
            "categories": self.categories.to_dict(),
            "availability": self.availability.to_dict(),
            "weighted_score": self.calculate_weighted_score(),
        }


@dataclass
class SiteSurroundings:
    """
    Оценка окружения участка КРТ.

    DEFAULT VALUES (из таблицы):
    - До 5 минут пешей доступности (0.6, балл 1.6)
    - До 10 минут пешей доступности (0.3, балл 3.8)
    - Более 15 минут пешей доступности (0.1, балл 9.4)
    """

    # Окружение (0.1) → Позитивное (0.25)
    surrounding_weight: float = 0.1
    positive_weight: float = 0.25

    # Зона 1: До 5 минут пешей доступности
    zone_5min: DistanceZone = field(
        default_factory=lambda: DistanceZone(
            name="До 5 минут пешей доступности",
            weight=0.6,
            score=1.6,
            categories=SurroundingCategory(
                education=0.5, medical=0.3, sport=0.1, retail=0.0, jobs=0.1
            ),
            availability=SurroundingAvailability(
                education=False,
                medical=False,
                sport=False,
                retail=False,
                jobs=False,
            ),
        )
    )

    # Зона 2: До 10 минут пешей доступности
    zone_10min: DistanceZone = field(
        default_factory=lambda: DistanceZone(
            name="До 10 минут пешей доступности",
            weight=0.3,
            score=3.8,
            categories=SurroundingCategory(
                education=0.5, medical=0.3, sport=0.1, retail=0.0, jobs=0.1
            ),
            availability=SurroundingAvailability(
                education=False,
                medical=False,
                sport=False,
                retail=False,
                jobs=False,
            ),
        )
    )

    # Зона 3: Более 15 минут пешей доступности
    zone_15min: DistanceZone = field(
        default_factory=lambda: DistanceZone(
            name="Более 15 минут пешей доступности",
            weight=0.1,
            score=9.4,
            categories=SurroundingCategory(
                education=0.5, medical=0.3, sport=0.1, retail=0.0, jobs=0.1
            ),
            availability=SurroundingAvailability(
                education=True,  # ПО УМОЛЧАНИЮ ВСЁ ЕСТЬ в 15+ мин
                medical=True,
                sport=True,
                retail=True,
                jobs=True,
            ),
        )
    )

    def calculate_total_score(self) -> float:
        """
        Рассчитать общий балл окружения участка.

        Returns:
            Общий балл [0, 10+]
        """
        score_5min = self.zone_5min.calculate_weighted_score()
        score_10min = self.zone_10min.calculate_weighted_score()
        score_15min = self.zone_15min.calculate_weighted_score()

        total = (
            (score_5min + score_10min + score_15min)
            * self.positive_weight
            * self.surrounding_weight
        )

        return float(total)

    def get_availability_summary(self) -> Dict[str, Dict[str, bool]]:
        """
        Получить сводку о наличии объектов по зонам.

        Returns:
            Словарь {зона: {категория: наличие}}
        """
        return {
            "5min": self.zone_5min.availability.to_dict(),
            "10min": self.zone_10min.availability.to_dict(),
            "15min": self.zone_15min.availability.to_dict(),
        }

    def to_dict(self) -> Dict:
        """Конвертация в словарь."""
        return {
            "surrounding_weight": self.surrounding_weight,
            "positive_weight": self.positive_weight,
            "zones": {
                "5min": self.zone_5min.to_dict(),
                "10min": self.zone_10min.to_dict(),
                "15min": self.zone_15min.to_dict(),
            },
            "total_score": self.calculate_total_score(),
            "availability_summary": self.get_availability_summary(),
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "SiteSurroundings":
        """
        Создать из словаря (для API).

        Args:
            data: Словарь с данными

        Returns:
            Экземпляр SiteSurroundings
        """

        def parse_zone(zone_data: Dict) -> DistanceZone:
            return DistanceZone(
                name=zone_data["name"],
                weight=zone_data["weight"],
                score=zone_data["score"],
                categories=SurroundingCategory(**zone_data["categories"]),
                availability=SurroundingAvailability(**zone_data["availability"]),
            )

        return cls(
            surrounding_weight=data.get("surrounding_weight", 0.1),
            positive_weight=data.get("positive_weight", 0.25),
            zone_5min=parse_zone(data["zones"]["5min"]),
            zone_10min=parse_zone(data["zones"]["10min"]),
            zone_15min=parse_zone(data["zones"]["15min"]),
        )


# DEFAULT INSTANCE (из таблицы пользователя)
DEFAULT_SITE_SURROUNDINGS = SiteSurroundings()

