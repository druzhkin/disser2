"""
Нормативный расчёт ТЭП (технико-экономических показателей)
по СНиП, СП и методическим рекомендациям
"""

from typing import Dict, Any
from dataclasses import dataclass


@dataclass
class InfrastructureNorms:
    """Нормативы обеспеченности инфраструктурой (по методике компенсации)"""
    
    # 1. Образование
    preschool_places_per_1000: float = 63.0     # мест в ДОУ на 1000 жителей
    school_places_per_1000: float = 124.0       # мест в СОШ на 1000 жителей
    
    # 2. Здравоохранение
    clinic_capacity_per_1000: float = 19.0      # посещений в поликлинике на 1000 жителей
    
    # 3. Спорт (890 м² на 1000 жителей)
    sport_area_m2_per_1000: float = 890.0
    
    # --- Удельные площади (м² на место/посещение)
    preschool_m2_per_place: float = 22.22
    school_m2_per_place: float = 24.46
    clinic_m2_per_visit: float = 30.0
    
    # --- Стоимость строительства (млн ₽ за м²)
    cost_per_m2_common: float = 0.233142       # 233 142 ₽/м² (школы, ДОУ, поликлиники)
    sport_cost_per_m2: float = 0.00127557      # 1 275 ₽/м² (ФОКи)
    road_cost_per_m2: float = 0.02             # 20 тыс ₽/м² (дороги)
    
    def get_category_costs(self) -> dict:
        """Возвращает словарь стоимостей по категориям"""
        return {
            "preschool": self.cost_per_m2_common,
            "school": self.cost_per_m2_common,
            "clinic": self.cost_per_m2_common,
            "sport": self.sport_cost_per_m2,
        }


@dataclass
class BuildingNorms:
    """Нормативы жилой и коммерческой застройки"""
    
    # Средняя обеспеченность жильём
    housing_m2_per_capita: float = 36.0      # м² общей площади на человека
    
    # Средняя площадь квартиры
    avg_apartment_m2: float = 65.0           # м² (для расчёта населения)
    
    # Доли в структуре застройки (по умолчанию)
    residential_share: float = 0.70          # 70% - жильё
    commercial_share: float = 0.10           # 10% - коммерция
    infrastructure_share: float = 0.20       # 20% - инфраструктура


def calculate_population(residential_area_m2: float, avg_apartment_m2: float = 65.0) -> int:
    """
    Расчёт расчётного населения по площади жилья
    
    Args:
        residential_area_m2: Жилая площадь в м²
        avg_apartment_m2: Средняя площадь квартиры
        
    Returns:
        Расчётное население (чел.)
    """
    apartments_count = residential_area_m2 / avg_apartment_m2
    avg_persons_per_apartment = 2.5  # среднее по РФ
    return int(apartments_count * avg_persons_per_apartment)


def calculate_base_tep(
    land_area_ga: float,
    density_m2_per_ga: float,
    norms: InfrastructureNorms = None,
    building_norms: BuildingNorms = None
) -> Dict[str, Any]:
    """
    Базовый расчёт ТЭП СТРОГО ПО НОРМАТИВАМ (ДО оптимизации)
    
    Алгоритм:
    1. GFA = площадь × плотность
    2. Жильё = GFA × 70% (норматив)
    3. Население = жильё / 36 м²/чел (норматив обеспеченности)
    4. Инфраструктура = сумма категорий ОТ НАСЕЛЕНИЯ (нормативы)
    5. Дороги = площадь участка × 18% (норматив планировки)
    6. Коммерция = GFA - жильё - инфраструктура (остаток)
    7. Инфр.коэффициент = инфраструктура / GFA (вторичный показатель)
    
    Args:
        land_area_ga: Площадь участка в гектарах
        density_m2_per_ga: Плотность застройки (м²/га)
        norms: Нормативы инфраструктуры
        building_norms: Нормативы застройки
        
    Returns:
        Словарь с ТЭП (все площади в м², CAPEX в млн ₽)
    """
    if norms is None:
        norms = InfrastructureNorms()
    if building_norms is None:
        building_norms = BuildingNorms()
    
    # 1. Общая площадь застройки (GFA)
    gfa_total = land_area_ga * density_m2_per_ga
    
    # 2. Жилая площадь (70% от GFA - норматив)
    residential_area = gfa_total * building_norms.residential_share
    
    # 3. Расчёт населения ОТ НОРМАТИВА обеспеченности (36 м²/чел)
    population = residential_area / building_norms.housing_m2_per_capita
    
    # 4. Инфраструктура СТРОГО ПО НОРМАТИВАМ от населения
    
    # 4.1. Образование
    preschool_places = (population / 1000) * norms.preschool_places_per_1000
    preschool_area = preschool_places * norms.preschool_m2_per_place
    preschool_capex = preschool_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    school_places = (population / 1000) * norms.school_places_per_1000
    school_area = school_places * norms.school_m2_per_place
    school_capex = school_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    # 4.2. Здравоохранение
    clinic_capacity = (population / 1000) * norms.clinic_capacity_per_1000
    clinic_area = clinic_capacity * norms.clinic_m2_per_visit
    clinic_capex = clinic_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    # 4.3. Спорт (ФОКи: 890 м² на 1000 жителей)
    sport_area = (population / 1000) * norms.sport_area_m2_per_1000
    sport_capex = sport_area * norms.sport_cost_per_m2  # 1 275 ₽/м²
    
    # 5. Сумма инфраструктурных площадей (от нормативов)
    # ТОЛЬКО 4 категории: ДОУ, школы, поликлиники, ФОКи
    infrastructure_area = (
        preschool_area + school_area + clinic_area + sport_area
    )
    
    # 6. Коммерция = остаток (GFA - жильё - инфра)
    commercial_area = gfa_total - residential_area - infrastructure_area
    
    # 7. Инфраструктурный коэффициент (вторичный, из факта)
    infrastructure_coefficient = infrastructure_area / gfa_total if gfa_total > 0 else 0
    
    # 8. CAPEX инфраструктуры (сумма по 4 категориям, в млн ₽)
    infrastructure_capex_total = (
        preschool_capex + school_capex + clinic_capex + sport_capex
    )
    
    # 9. Sanity check: сумма площадей = GFA
    total_check = residential_area + commercial_area + infrastructure_area
    assert abs(total_check - gfa_total) < 1e-3, f"GFA баланс нарушен: {total_check:.1f} != {gfa_total:.1f}"
    
    return {
        "gfa_total": gfa_total,
        "residential_area": residential_area,
        "commercial_area": commercial_area,
        "infrastructure_area": infrastructure_area,
        "infrastructure_coefficient": infrastructure_coefficient,
        "population": population,
        "land_area_ga": land_area_ga,
        "infrastructure_breakdown": {
            "preschool": {
                "places": preschool_places,
                "area_m2": preschool_area,
                "capex_mln": preschool_capex,
            },
            "school": {
                "places": school_places,
                "area_m2": school_area,
                "capex_mln": school_capex,
            },
            "clinic": {
                "capacity": clinic_capacity,
                "area_m2": clinic_area,
                "capex_mln": clinic_capex,
            },
            "sport": {
                "area_m2": sport_area,
                "capex_mln": sport_capex,
            },
        },
        "infrastructure_capex_total": infrastructure_capex_total,
    }


def apply_optimization_delta(
    base_tep: Dict[str, Any],
    delta_infra_pct: float,
    delta_housing_pct: float = 0.0,
    norms: InfrastructureNorms = None,
    building_norms: BuildingNorms = None
) -> Dict[str, Any]:
    """
    Применить результаты оптимизации СТРОГО ПО НОРМАТИВАМ
    
    КРИТИЧЕСКИ ВАЖНО:
    1. Пересчёт ТОЛЬКО от нормативов (НЕ масштабирование!)
    2. Сохранение GFA баланса: жильё + коммерция + инфра = GFA
    3. Население от нового жилья (36 м²/чел)
    4. Все категории инфры от нового населения
    5. Дороги от площади участка (фиксированы)
    6. Коммерция = остаток (компенсирует изменения)
    
    Args:
        base_tep: Базовые ТЭП (результат calculate_base_tep)
        delta_infra_pct: Изменение инфраструктуры в %
        delta_housing_pct: Изменение жилья в %
        norms: Нормативы инфраструктуры
        building_norms: Нормативы застройки
        
    Returns:
        Обновлённые ТЭП (ПОСЛЕ оптимизации)
    """
    if norms is None:
        norms = InfrastructureNorms()
    if building_norms is None:
        building_norms = BuildingNorms()
    
    # 1. GFA остаётся фиксированным
    gfa_total = base_tep["gfa_total"]
    land_area_ga = base_tep["land_area_ga"]
    
    # 2. Применить дельту к жилой площади
    residential_area = base_tep["residential_area"] * (1 + delta_housing_pct / 100)
    
    # 3. Пересчитать население ОТ НОВОЙ жилой площади (36 м²/чел)
    population = residential_area / building_norms.housing_m2_per_capita
    
    # 4. ПОЛНЫЙ ПЕРЕСЧЁТ инфраструктуры ОТ НОРМАТИВОВ (от нового населения)
    
    # 4.1. Образование
    preschool_places = (population / 1000) * norms.preschool_places_per_1000
    preschool_area = preschool_places * norms.preschool_m2_per_place
    preschool_capex = preschool_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    school_places = (population / 1000) * norms.school_places_per_1000
    school_area = school_places * norms.school_m2_per_place
    school_capex = school_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    # 4.2. Здравоохранение
    clinic_capacity = (population / 1000) * norms.clinic_capacity_per_1000
    clinic_area = clinic_capacity * norms.clinic_m2_per_visit
    clinic_capex = clinic_area * norms.cost_per_m2_common  # 233 142 ₽/м²
    
    # 4.3. Спорт (ФОКи: 890 м² на 1000 жителей)
    sport_area = (population / 1000) * norms.sport_area_m2_per_1000
    sport_capex = sport_area * norms.sport_cost_per_m2  # 1 275 ₽/м²
    
    # 5. Сумма инфраструктурной площади (от нормативов, БЕЗ масштабирования!)
    # ТОЛЬКО 4 категории: ДОУ, школы, поликлиники, ФОКи
    infrastructure_area = (
        preschool_area + school_area + clinic_area + sport_area
    )
    
    # 6. Коммерция = остаток (обеспечивает GFA баланс)
    commercial_area = gfa_total - residential_area - infrastructure_area
    
    # 7. Инфраструктурный коэффициент (вторичный, из факта)
    infrastructure_coefficient = infrastructure_area / gfa_total if gfa_total > 0 else 0
    
    # 8. CAPEX инфраструктуры (сумма по 4 категориям, в млн ₽)
    infrastructure_capex_total = (
        preschool_capex + school_capex + clinic_capex + sport_capex
    )
    
    # 9. Sanity check: сумма площадей = GFA
    total_check = residential_area + commercial_area + infrastructure_area
    assert abs(total_check - gfa_total) < 1e-3, \
        f"GFA баланс нарушен после оптимизации: {total_check:.1f} != {gfa_total:.1f}"
    
    return {
        "gfa_total": gfa_total,
        "residential_area": residential_area,
        "commercial_area": commercial_area,
        "infrastructure_area": infrastructure_area,
        "infrastructure_coefficient": infrastructure_coefficient,
        "population": population,
        "land_area_ga": land_area_ga,
        "infrastructure_breakdown": {
            "preschool": {
                "places": preschool_places,
                "area_m2": preschool_area,
                "capex_mln": preschool_capex,
            },
            "school": {
                "places": school_places,
                "area_m2": school_area,
                "capex_mln": school_capex,
            },
            "clinic": {
                "capacity": clinic_capacity,
                "area_m2": clinic_area,
                "capex_mln": clinic_capex,
            },
            "sport": {
                "area_m2": sport_area,
                "capex_mln": sport_capex,
            },
        },
        "infrastructure_capex_total": infrastructure_capex_total,
    }

