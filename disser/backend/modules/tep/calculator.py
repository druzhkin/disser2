"""Модуль расчета технико-экономических показателей (ТЭП) по нормативам."""

from typing import Dict, Optional
from dataclasses import dataclass, field
from backend.core.errors import ValidationError


@dataclass
class TepInput:
    """Входные данные для расчета ТЭП."""
    land_area_ga: float  # Площадь участка (га)
    density: float       # Плотность застройки
    population: int      # Количество жителей
    non_residential_ratio: float = 0.15  # Доля нежилой (по умолчанию 15%)
    infrastructure_distances: Dict[str, int] = field(default_factory=dict)  # Расстояния до инфраструктуры (м)

    def validate(self) -> None:
        """Валидация входных данных."""
        if self.land_area_ga <= 0:
            raise ValidationError("Площадь участка должна быть > 0")
        if not (1.0 <= self.density <= 5.0):
            raise ValidationError("Плотность должна быть в диапазоне [1.0, 5.0]")
        if self.population < 0:
            raise ValidationError("Население не может быть отрицательным")
        if not (0 <= self.non_residential_ratio <= 0.5):
            raise ValidationError("Доля нежилой должна быть в [0, 0.5]")


@dataclass
class TepAreas:
    """Площади застройки."""
    residential: float      # Жилая (м²)
    retail: float           # Ретейл (м²)
    commercial: float       # Коммерческая (м²)
    social: float           # Социальная (м²)
    total_built: float      # Общая застройка (м²)


@dataclass
class TepJobs:
    """Рабочие места."""
    retail: int             # В ретейле
    commercial: int         # В коммерции
    retail_msp_count: int   # Количество МСП ритейл
    total: int              # Всего


@dataclass
class TepSocialInfra:
    """Социальная инфраструктура."""
    school_places: int      # Школьные места
    kindergarten_places: int  # Места в садах
    sport_area: float       # Спортивные объекты (м²)
    medical_area: float     # Медицинские объекты (м²)
    green_area: float       # Благоустройство (м²)


@dataclass
class TepResult:
    """Результат расчета ТЭП."""
    input_data: TepInput
    areas: TepAreas
    jobs: TepJobs
    social_infra: TepSocialInfra
    infrastructure_distances: Dict[str, int] = field(default_factory=dict)
    """Расстояния до объектов инфраструктуры в метрах."""

    def to_dict(self) -> Dict:
        """Преобразование в словарь."""
        return {
            "input": {
                "land_area_ga": self.input_data.land_area_ga,
                "density": self.input_data.density,
                "population": self.input_data.population,
                "non_residential_ratio": self.input_data.non_residential_ratio,
            },
            "areas": {
                "residential": self.areas.residential,
                "retail": self.areas.retail,
                "commercial": self.areas.commercial,
                "social": self.areas.social,
                "total_built": self.areas.total_built,
            },
            "jobs": {
                "retail": self.jobs.retail,
                "commercial": self.jobs.commercial,
                "total": self.jobs.total,
            },
            "social_infra": {
                "school_places": self.social_infra.school_places,
                "kindergarten_places": self.social_infra.kindergarten_places,
                "sport_area": self.social_infra.sport_area,
                "medical_area": self.social_infra.medical_area,
                "green_area": self.social_infra.green_area,
            }
        }


class TepCalculator:
    """Расчет технико-экономических показателей по нормативам."""

    def __init__(self, norms: Optional[Dict] = None):
        """
        Инициализация калькулятора.

        Args:
            norms: Пользовательские нормативы (опционально)
        """
        self.norms = norms or self._get_default_norms()

    @staticmethod
    def _get_default_norms() -> Dict:
        """Получить нормативы по умолчанию."""
        return {
            "living_area_per_resident": 30,
            "retail_ratio": 0.10,
            "social_ratio": 0.05,
            "jobs_per_100m2_retail": 2.5,
            "jobs_per_100m2_commercial": 10,
            "msp_area_per_unit": 50,  # м² на один МСП ритейл
            "school_places_per_1000": 125,
            "kindergarten_places_per_1000": 75,
            "sport_area_per_resident": 0.2,
            "medical_area_per_resident": 0.15,
            "green_area_ratio": 0.25,
        }

    def calculate(self, input_data: TepInput) -> TepResult:
        """
        Расчет всех ТЭП.

        Args:
            input_data: Входные данные

        Returns:
            Результат расчета

        Raises:
            ValidationError: Если входные данные невалидны
        """
        input_data.validate()

        areas = self._calculate_areas(input_data)
        jobs = self._calculate_jobs(areas)
        social_infra = self._calculate_social_infra(input_data)

        return TepResult(
            input_data=input_data,
            areas=areas,
            jobs=jobs,
            social_infra=social_infra,
            infrastructure_distances=input_data.infrastructure_distances
        )

    def _calculate_areas(self, input_data: TepInput) -> TepAreas:
        """Расчет площадей застройки."""
        # Общая площадь застройки = плотность × площадь участка
        land_area_m2 = input_data.land_area_ga * 10_000  # га → м²
        total_built = input_data.density * land_area_m2

        # Жилая площадь
        residential = total_built * (1 - input_data.non_residential_ratio)

        # Нежилая площадь
        non_residential = total_built * input_data.non_residential_ratio
        retail = non_residential * self.norms["retail_ratio"] / input_data.non_residential_ratio
        commercial = non_residential - retail

        # Социальная инфраструктура (часть жилой)
        social = residential * self.norms["social_ratio"]
        residential = residential - social

        return TepAreas(
            residential=round(residential, 2),
            retail=round(retail, 2),
            commercial=round(commercial, 2),
            social=round(social, 2),
            total_built=round(total_built, 2)
        )

    def _calculate_jobs(self, areas: TepAreas) -> TepJobs:
        """Расчет количества рабочих мест."""
        jobs_retail = int(
            areas.retail / 100 * self.norms["jobs_per_100m2_retail"]
        )
        jobs_commercial = int(
            areas.commercial / 100 * self.norms["jobs_per_100m2_commercial"]
        )

        # Количество МСП ритейл
        retail_msp_count = int(
            areas.retail / self.norms["msp_area_per_unit"]
        )

        return TepJobs(
            retail=jobs_retail,
            commercial=jobs_commercial,
            retail_msp_count=retail_msp_count,
            total=jobs_retail + jobs_commercial
        )

    def _calculate_social_infra(self, input_data: TepInput) -> TepSocialInfra:
        """Расчет социальной инфраструктуры."""
        pop = input_data.population
        land_area_m2 = input_data.land_area_ga * 10_000

        # Места в школах и садах (на 1000 жителей)
        school_places = int(
            pop / 1000 * self.norms["school_places_per_1000"]
        )
        kindergarten_places = int(
            pop / 1000 * self.norms["kindergarten_places_per_1000"]
        )

        # Площади объектов (на человека)
        sport_area = round(
            pop * self.norms["sport_area_per_resident"], 2
        )
        medical_area = round(
            pop * self.norms["medical_area_per_resident"], 2
        )

        # Благоустройство (% от площади участка)
        green_area = round(
            land_area_m2 * self.norms["green_area_ratio"], 2
        )

        return TepSocialInfra(
            school_places=school_places,
            kindergarten_places=kindergarten_places,
            sport_area=sport_area,
            medical_area=medical_area,
            green_area=green_area
        )
