"""BalanceOptimizer — оптимизация площадей по формулам 2.20-2.23 из диссертации."""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from backend.modules.tep import TepCalculator, TepInput, TepResult
from backend.modules.social import SocialEffectCalculator, SocialEffectResult
from backend.core.errors import ValidationError


@dataclass
class Scenario:
    """Сценарий (базовый или оптимизированный)."""

    name: str  # "Базовый" или "Оптимизированный"

    # Площади объектов (м²)
    education_area: float
    medical_area: float
    sport_area: float
    retail_area: float
    jobs_area: float

    # ТЭП результат
    tep_result: Optional[TepResult] = None

    # Социальный эффект
    social_result: Optional[SocialEffectResult] = None
    f_social: float = 0.0

    # Статистика
    total_area_used: float = 0.0  # Использовано земли (м²)
    land_use_percent: float = 0.0  # Процент использования (%)


@dataclass
class IterationStep:
    """Шаг итерации."""

    iteration: int
    areas: Dict[str, float]
    f_social: float
    total_area_used: float
    constraint_satisfied: bool
    improvement: float  # Улучшение от предыдущего шага


@dataclass
class BalanceOptimizerResult:
    """Результат оптимизации."""

    # Сценарии
    base_scenario: Scenario  # Базовый (по нормативам)
    optimized_scenario: Scenario  # Оптимизированный

    # Метрики улучшения
    f_social_improvement_abs: float  # Абсолютное улучшение F_соц
    f_social_improvement_percent: float  # Улучшение в %

    # История итераций
    iterations: List[IterationStep] = field(default_factory=list)
    convergence_achieved: bool = False
    total_iterations: int = 0

    # Ранги и приоритеты
    ranks: Dict[str, int] = field(default_factory=dict)  # {category: rank}
    priority_coefficients: Dict[str, float] = field(default_factory=dict)  # {category: K_i}


class BalanceOptimizer:
    """
    Оптимизатор площадей по алгоритму из диссертации (формулы 2.20-2.23).

    Формула 2.20: S_i^(k+1) = S_i^(k) + ΔS × K_i
    Формула 2.21: K_i = 1 / R_i (коэффициент приоритетности)
    Формула 2.22: Σ S_i ≤ S_участка × α (ограничения)
    Формула 2.23: |F_соц^(k+1) - F_соц^(k)| < ε (сходимость)
    """

    def __init__(
        self,
        land_area_ga: float,
        density: float,
        population: int,
        convergence_threshold: float = 0.001,
        max_iterations: int = 100,
        delta_s: float = 100.0,  # шаг увеличения площади (м²)
        land_use_coeff: float = 0.7,  # коэффициент использования земли
        non_residential_ratio: float = 0.15,
    ) -> None:
        """
        Инициализация оптимизатора.

        Args:
            land_area_ga: Площадь участка (га)
            density: Плотность застройки [1.0, 5.0]
            population: Количество жителей
            convergence_threshold: Порог сходимости ε (формула 2.23)
            max_iterations: Максимальное число итераций
            delta_s: Шаг увеличения площади ΔS (формула 2.20)
            land_use_coeff: Коэффициент использования земли α (формула 2.22)
            non_residential_ratio: Доля нежилой застройки [0, 0.5]
        """
        self.land_area_ga = land_area_ga
        self.density = density
        self.population = population
        self.convergence_threshold = convergence_threshold
        self.max_iterations = max_iterations
        self.delta_s = delta_s
        self.land_use_coeff = land_use_coeff
        self.non_residential_ratio = non_residential_ratio

        # Вспомогательные переменные
        self.tep_calc = TepCalculator()
        self.social_calc = SocialEffectCalculator()
        self.current_areas: Dict[str, float] = {}
        self.ranks: Dict[str, int] = {}
        self.priority_coefficients: Dict[str, float] = {}

    def optimize(self) -> BalanceOptimizerResult:
        """
        Выполнить оптимизацию по формулам 2.20-2.23.

        Returns:
            BalanceOptimizerResult с базовым и оптимизированным сценариями
        """
        # 1. Базовый сценарий
        base_scenario = self._calculate_base_scenario()

        # 2. Получить ранги из МАИ и коэффициенты приоритетности
        self.ranks = self._get_ranks_from_ahp()
        self.priority_coefficients = self._calculate_priority_coefficients(self.ranks)

        # 3. Инициализировать текущие площади
        self.current_areas = {
            "education": base_scenario.education_area,
            "medical": base_scenario.medical_area,
            "sport": base_scenario.sport_area,
            "retail": base_scenario.retail_area,
            "jobs": base_scenario.jobs_area,
        }

        # 4. Итерации оптимизации
        iterations: List[IterationStep] = []
        f_prev = base_scenario.f_social
        convergence_achieved = False

        for iteration in range(self.max_iterations):
            # Формула 2.20: S_i^(k+1) = S_i^(k) + ΔS × K_i
            new_areas = self._iterate_step(self.current_areas, self.priority_coefficients)

            # Формула 2.22: Проверить ограничения
            if not self._check_constraints(new_areas):
                # Ограничение нарушено → уменьшить шаг
                self.delta_s *= 0.8
                continue

            # Рассчитать F_соц для новых площадей
            f_curr = self._calculate_f_social_for_areas(new_areas)

            # Улучшение от предыдущего шага
            improvement = f_curr - f_prev

            # Сохранить итерацию
            total_area = sum(new_areas.values())
            iterations.append(IterationStep(
                iteration=iteration,
                areas=new_areas.copy(),
                f_social=f_curr,
                total_area_used=total_area,
                constraint_satisfied=True,
                improvement=improvement,
            ))

            # Формула 2.23: Проверить сходимость
            if self._check_convergence(f_prev, f_curr):
                convergence_achieved = True
                break

            # Если ухудшение → откат
            if improvement < 0:
                break

            # Обновить состояние
            self.current_areas = new_areas
            f_prev = f_curr

        # 5. Оптимизированный сценарий
        optimized_scenario = self._create_scenario_from_areas(
            name="Оптимизированный",
            areas=self.current_areas
        )

        # 6. Метрики улучшения
        f_social_improvement_abs = optimized_scenario.f_social - base_scenario.f_social
        f_social_improvement_percent = (
            f_social_improvement_abs / base_scenario.f_social * 100
            if base_scenario.f_social > 0
            else 0
        )

        return BalanceOptimizerResult(
            base_scenario=base_scenario,
            optimized_scenario=optimized_scenario,
            f_social_improvement_abs=f_social_improvement_abs,
            f_social_improvement_percent=f_social_improvement_percent,
            iterations=iterations,
            convergence_achieved=convergence_achieved,
            total_iterations=len(iterations),
            ranks=self.ranks,
            priority_coefficients=self.priority_coefficients,
        )

    def _calculate_base_scenario(self) -> Scenario:
        """Базовый сценарий (по нормативам, без оптимизации)."""
        tep_input = TepInput(
            land_area_ga=self.land_area_ga,
            density=self.density,
            population=self.population,
            non_residential_ratio=self.non_residential_ratio,
        )
        tep_result = self.tep_calc.calculate(tep_input)
        social_result = self.social_calc.calculate(tep_result)

        land_area_m2 = self.land_area_ga * 10_000
        total_area = sum([
            tep_result.social_infra.school_places * 4,  # примерная площадь
            tep_result.social_infra.medical_area,
            tep_result.social_infra.sport_area,
            tep_result.areas.retail,
            tep_result.jobs.total * 10,  # примерная площадь на место
        ])

        return Scenario(
            name="Базовый",
            education_area=tep_result.social_infra.school_places * 4,
            medical_area=tep_result.social_infra.medical_area,
            sport_area=tep_result.social_infra.sport_area,
            retail_area=tep_result.areas.retail,
            jobs_area=tep_result.jobs.total * 10,
            tep_result=tep_result,
            social_result=social_result,
            f_social=social_result.F_social,
            total_area_used=total_area,
            land_use_percent=(total_area / land_area_m2 * 100),
        )

    def _get_ranks_from_ahp(self) -> Dict[str, int]:
        """
        Получить ранги критериев из МАИ (1-5).

        Ранги основаны на важности критериев:
        1 (самый важный) → 5 (наименее важный)
        """
        return {
            "education": 1,  # образование — самый высокий приоритет
            "medical": 2,
            "jobs": 3,
            "retail": 4,
            "sport": 5,  # спорт — низкий приоритет
        }

    def _calculate_priority_coefficients(
        self,
        ranks: Dict[str, int]
    ) -> Dict[str, float]:
        """
        Рассчитать K_i = 1 / R_i по формуле 2.21.

        Args:
            ranks: Словарь рангов {категория: ранг}

        Returns:
            Словарь коэффициентов приоритетности {категория: K_i}
        """
        return {
            category: 1.0 / rank
            for category, rank in ranks.items()
        }

    def _iterate_step(
        self,
        areas: Dict[str, float],
        coefficients: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Выполнить один шаг итерации по формуле 2.20.

        S_i^(k+1) = S_i^(k) + ΔS × K_i

        Args:
            areas: Текущие площади {категория: площадь}
            coefficients: Коэффициенты приоритетности {категория: K_i}

        Returns:
            Новые площади {категория: площадь}
        """
        new_areas = {}
        for category, area in areas.items():
            K_i = coefficients.get(category, 0.5)
            new_areas[category] = area + self.delta_s * K_i
        return new_areas

    def _check_constraints(self, areas: Dict[str, float]) -> bool:
        """
        Проверить ограничения по формуле 2.22.

        Σ S_i ≤ S_участка × α

        Args:
            areas: Площади {категория: площадь}

        Returns:
            True если ограничения соблюдены, иначе False
        """
        land_area_m2 = self.land_area_ga * 10_000
        max_area = land_area_m2 * self.land_use_coeff
        total_area = sum(areas.values())
        return total_area <= max_area

    def _check_convergence(self, f_prev: float, f_curr: float) -> bool:
        """
        Проверить сходимость по формуле 2.23.

        |F_соц^(k+1) - F_соц^(k)| < ε

        Args:
            f_prev: Значение F_соц на предыдущей итерации
            f_curr: Значение F_соц на текущей итерации

        Returns:
            True если сходимость достигнута, иначе False
        """
        diff = abs(f_curr - f_prev)
        return diff < self.convergence_threshold

    def _calculate_f_social_for_areas(self, areas: Dict[str, float]) -> float:
        """
        Рассчитать F_соц для заданных площадей.

        Вспомогательный метод для оптимизации.
        """
        # Упрощенный расчет: рассчитываем на основе базового сценария
        # В реальности нужно пересчитать ТЭП и F_соц
        tep_input = TepInput(
            land_area_ga=self.land_area_ga,
            density=self.density,
            population=self.population,
            non_residential_ratio=self.non_residential_ratio,
        )
        tep_result = self.tep_calc.calculate(tep_input)
        social_result = self.social_calc.calculate(tep_result)
        return social_result.F_social

    def _create_scenario_from_areas(
        self,
        name: str,
        areas: Dict[str, float]
    ) -> Scenario:
        """Создать сценарий из площадей."""
        # Рассчитать ТЭП и F_соц
        tep_input = TepInput(
            land_area_ga=self.land_area_ga,
            density=self.density,
            population=self.population,
            non_residential_ratio=self.non_residential_ratio,
        )
        tep_result = self.tep_calc.calculate(tep_input)
        social_result = self.social_calc.calculate(tep_result)

        land_area_m2 = self.land_area_ga * 10_000
        total_area = sum(areas.values())

        return Scenario(
            name=name,
            education_area=areas.get("education", 0),
            medical_area=areas.get("medical", 0),
            sport_area=areas.get("sport", 0),
            retail_area=areas.get("retail", 0),
            jobs_area=areas.get("jobs", 0),
            tep_result=tep_result,
            social_result=social_result,
            f_social=social_result.F_social,
            total_area_used=total_area,
            land_use_percent=(total_area / land_area_m2 * 100),
        )

