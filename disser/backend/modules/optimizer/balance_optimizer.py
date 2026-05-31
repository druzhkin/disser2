"""BalanceOptimizer — оптимизация площадей по формулам 2.20-2.23 из диссертации."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import logging

from backend.modules.tep import TepCalculator, TepInput, TepResult
from backend.modules.social import SocialEffectCalculator, SocialEffectResult
from backend.core.errors import ValidationError

log = logging.getLogger("balance_optimizer")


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

    def to_dict(self) -> Dict[str, Any]:
        """Конвертировать результат в словарь для экспорта."""
        from dataclasses import asdict
        return asdict(self)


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
        infrastructure_distances: Optional[Dict[str, int]] = None,
        use_mai_weights: bool = True,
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
            infrastructure_distances: Расстояния до объектов инфраструктуры (м)
            use_mai_weights: Использовать МАИ для расчета весов (default: True)
        """
        self.land_area_ga = land_area_ga
        self.density = density
        self.population = population
        self.convergence_threshold = convergence_threshold
        self.max_iterations = max_iterations
        self.delta_s = delta_s
        self.land_use_coeff = land_use_coeff
        self.non_residential_ratio = non_residential_ratio
        self.infrastructure_distances = infrastructure_distances or {}
        self.use_mai_weights = use_mai_weights

        # Вспомогательные переменные
        self.tep_calc = TepCalculator()
        self.social_calc = SocialEffectCalculator(
            infrastructure_distances=self.infrastructure_distances,
            use_mai_weights=self.use_mai_weights
        )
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

            # DEBUGGING: Логировать изменения площадей
            log.info(f"Iteration {iteration}: areas before: {self.current_areas}")
            log.info(f"Iteration {iteration}: areas after:  {new_areas}")

            # Формула 2.22: Проверить ограничения
            if not self._check_constraints(new_areas):
                # Ограничение нарушено → уменьшить шаг
                self.delta_s *= 0.8
                continue

            # Рассчитать F_соц для новых площадей
            f_curr = self._calculate_f_social_for_areas(new_areas)

            # Улучшение от предыдущего шага
            improvement = f_curr - f_prev

            # DEBUGGING: Подробное логирование
            log.info(
                f"Iteration {iteration}: f_prev={f_prev:.4f}, f_curr={f_curr:.4f}, "
                f"improvement={improvement:.4f}, delta_s={self.delta_s:.1f}"
            )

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
            diff = abs(f_curr - f_prev)
            if self._check_convergence(f_prev, f_curr):
                log.info(f"Convergence achieved: diff={diff:.6f} < threshold={self.convergence_threshold}")
                convergence_achieved = True
                break

            # Если ухудшение → откат
            if improvement < 0:
                log.info(f"Improvement negative: {improvement:.4f}, stopping")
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
            infrastructure_distances=self.infrastructure_distances,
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
        # Создать TepResult с новыми площадями из оптимизации
        # (вместо того чтобы пересчитывать через TepCalculator)
        tep_input = TepInput(
            land_area_ga=self.land_area_ga,
            density=self.density,
            population=self.population,
            non_residential_ratio=self.non_residential_ratio,
            infrastructure_distances=self.infrastructure_distances,
        )
        # Получить базовый TepResult для структуры
        base_tep = self.tep_calc.calculate(tep_input)

        # Обновить площади социальной инфраструктуры на основе areas
        # education, medical, sport из areas, остальное из base_tep
        from dataclasses import replace
        modified_tep = replace(
            base_tep,
            social_infra=replace(
                base_tep.social_infra,
                # Площади преобразуем обратно в количество мест/площадь
                school_places=int(areas.get('education', base_tep.social_infra.school_places * 4) / 4),
                medical_area=areas.get('medical', base_tep.social_infra.medical_area),
                sport_area=areas.get('sport', base_tep.social_infra.sport_area),
            ),
            areas=replace(
                base_tep.areas,
                retail=areas.get('retail', base_tep.areas.retail),
            ),
            jobs=replace(
                base_tep.jobs,
                total=int(areas.get('jobs', base_tep.jobs.total * 10) / 10),
            ),
        )

        # Рассчитать F_соц для модифицированного TepResult
        social_result = self.social_calc.calculate(modified_tep)
        log.info(f"  F_social calculated: {social_result.F_social:.4f} for areas={areas}")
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
            infrastructure_distances=self.infrastructure_distances,
        )
        tep_result = self.tep_calc.calculate(tep_input)
        social_result = self.social_calc.calculate(tep_result)

        # ИСПРАВЛЕНО: Использовать F_social для ЭТИХ площадей, а не базовый
        f_social_for_areas = self._calculate_f_social_for_areas(areas)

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
            f_social=f_social_for_areas,  # ИСПРАВЛЕНО: Используем правильный F_social
            total_area_used=total_area,
            land_use_percent=(total_area / land_area_m2 * 100),
        )

    # ============================================================================
    # МЕТОДЫ ДЛЯ AREA OPTIMIZER (формулы 2.20-2.23)
    # ============================================================================

    def _calculate_f_social_from_areas(self, areas: Dict[str, float]) -> float:
        """
        Wrapper для SocialEffectCalculator: площади → F_social.

        Конвертирует площади социальных объектов в формат TepResult
        и рассчитывает F_social.

        Args:
            areas: Площади от AreaOptimizer
                {
                    "education": 3000.0,  # ДОУ/СОШ площадь (м²)
                    "medical": 1537.5,    # Поликлиники (м²)
                    "sport": 864.5,       # Спорт (м²)
                    "retail_msp": 500.0   # Ритейл (м²)
                }

        Returns:
            float: F_social
        """
        from dataclasses import replace

        # 1. Создать базовый TepResult (если еще не создан)
        if not hasattr(self, '_base_tep_result'):
            tep_input = TepInput(
                land_area_ga=self.land_area_ga,
                density=self.density,
                population=self.population,
                non_residential_ratio=self.non_residential_ratio,
                infrastructure_distances=self.infrastructure_distances,
            )
            self._base_tep_result = self.tep_calc.calculate(tep_input)

        # 2. Конвертировать площади в количество мест/объектов
        # Образование: 15 м² на место (норматив ДОУ + СОШ)
        education_places = int(areas.get("education", 0) / 15)

        # Распределить между ДОУ и СОШ (примерно 40% ДОУ, 60% СОШ)
        kindergarten_places = int(education_places * 0.4)
        school_places = education_places - kindergarten_places

        # 3. Создать новый TepSocialInfra с обновленными значениями
        new_social_infra = replace(
            self._base_tep_result.social_infra,
            school_places=school_places,
            kindergarten_places=kindergarten_places,
            medical_area=areas.get("medical", 0),
            sport_area=areas.get("sport", 0),
        )

        # 4. Обновить TepAreas (социальная площадь)
        total_social_area = sum(areas.values())
        new_areas = replace(
            self._base_tep_result.areas,
            social=total_social_area
        )

        # 5. Создать новый TepResult
        modified_tep_result = replace(
            self._base_tep_result,
            social_infra=new_social_infra,
            areas=new_areas
        )

        # 6. Рассчитать F_social
        social_result = self.social_calc.calculate(modified_tep_result)

        return social_result.F_social

    def _get_base_social_areas_for_optimizer(self) -> Dict[str, float]:
        """
        Получает базовые площади социальных объектов для AreaOptimizer.

        Returns:
            {"education": 2600.0, "medical": 800.0, "sport": 1020.0, "retail_msp": 500.0}
        """
        # Рассчитать базовый сценарий
        base_scenario = self._calculate_base_scenario()

        # Конвертировать количество мест в площади
        # Образование: 15 м² на место
        education_places = (
            base_scenario.tep_result.social_infra.school_places +
            base_scenario.tep_result.social_infra.kindergarten_places
        )
        education_area = education_places * 15

        return {
            "education": education_area,
            "medical": base_scenario.tep_result.social_infra.medical_area,
            "sport": base_scenario.tep_result.social_infra.sport_area,
            "retail_msp": base_scenario.tep_result.areas.retail  # Используем retail area
        }

    def _get_priority_ranks_for_optimizer(self) -> Dict[str, int]:
        """
        Получает ранги приоритетности из весов МАИ.

        Логика:
        - Объекты сортируются по весам МАИ (убывание)
        - Самый большой вес → ранг 1 (самый высокий приоритет)

        Returns:
            {"education": 1, "medical": 2, "sport": 3, "retail_msp": 4}
        """
        # Веса из МАИ
        mai_weights = self.social_calc.weights

        log.info(f"МАИ веса: {mai_weights}")

        # Сортировка по убыванию весов
        sorted_criteria = sorted(
            mai_weights.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Назначение рангов
        ranks = {}
        for rank, (criterion, weight) in enumerate(sorted_criteria, start=1):
            ranks[criterion] = rank

        log.info(f"Ранги приоритетности (из весов МАИ): {ranks}")

        return ranks

    def optimize_with_area_algorithm(self, max_total_area: Optional[float] = None) -> Dict[str, Any]:
        """
        Оптимизация площадей социальных объектов по алгоритму из диссертации.

        Использует формулы 2.20-2.23 для итеративного увеличения площадей.

        Args:
            max_total_area: Максимальная площадь социальных объектов (м²)
                            Если None, используется 40% от общей площади участка

        Returns:
            Dict с результатами оптимизации
        """
        from backend.modules.optimizer.area_optimizer import AreaOptimizer

        log.info("Начало оптимизации с AreaOptimizer (формулы 2.20-2.23)")

        # 1. Базовые площади и ранги
        base_areas = self._get_base_social_areas_for_optimizer()
        ranks = self._get_priority_ranks_for_optimizer()

        # 2. Ограничение по площади
        if max_total_area is None:
            land_area_m2 = self.land_area_ga * 10000
            max_total_area = land_area_m2 * 0.4  # 40% от участка

        # 3. Создать wrapper для SocialEffectCalculator
        def f_social_calculator(areas: Dict[str, float]) -> float:
            """Wrapper: площади → F_social."""
            return self._calculate_f_social_from_areas(areas)

        # 4. Оптимизатор площадей
        area_optimizer = AreaOptimizer(
            base_areas=base_areas,
            ranks=ranks,
            max_total_area=max_total_area,
            max_n=100
        )

        # 5. Запустить оптимизацию
        result = area_optimizer.optimize(
            f_social_calculator=f_social_calculator
        )

        # 6. Метрики
        growth = result.optimized_f_social / result.base_f_social if result.base_f_social > 0 else 1.0

        log.info(f"Оптимизация завершена: N={result.optimal_n}")
        log.info(f"F_соц: {result.base_f_social:.4f} → {result.optimized_f_social:.4f} ({growth:.2f}x)")
        log.info(f"Приросты площадей: {result.area_increases}")

        # 7. Вернуть результаты
        return {
            "base_areas": result.base_areas,
            "optimized_areas": result.optimized_areas,
            "area_increases": result.area_increases,
            "optimal_n": result.optimal_n,
            "base_f_social": result.base_f_social,
            "optimized_f_social": result.optimized_f_social,
            "f_social_growth": growth,
            "iterations": result.iterations,
            "ranks": ranks
        }

