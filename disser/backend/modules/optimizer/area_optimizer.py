"""
Алгоритм итеративного увеличения площадей социальных объектов.

Реализует формулы 2.20-2.23 из диссертации.
"""

from typing import Dict, Tuple, Optional, Any
from dataclasses import dataclass, field
import logging

log = logging.getLogger("area_optimizer")


@dataclass
class AreaOptimizationResult:
    """Результат оптимизации площадей."""

    optimal_n: int
    """Оптимальное значение параметра N."""

    base_areas: Dict[str, float]
    """Базовые площади до оптимизации, кв.м."""

    optimized_areas: Dict[str, float]
    """Оптимизированные площади, кв.м."""

    area_increases: Dict[str, float]
    """Приросты площадей ΔX_i, кв.м."""

    base_irr: float
    """IRR до оптимизации."""

    optimized_irr: float
    """IRR после оптимизации."""

    base_f_social: float
    """F_соц до оптимизации."""

    optimized_f_social: float
    """F_соц после оптимизации."""

    iterations: int
    """Количество итераций."""

    trajectory: Dict[int, Tuple[float, float]] = field(default_factory=dict)
    """Траектория оптимизации: N → (IRR, F_соц)."""


class AreaOptimizer:
    """
    Оптимизатор площадей социальных объектов по алгоритму из диссертации.

    Использует метод итеративного увеличения площадей с учетом приоритетности
    (формулы 2.20-2.23).
    """

    def __init__(
        self,
        base_areas: Dict[str, float],
        ranks: Dict[str, int],
        max_total_area: Optional[float] = None,
        max_n: int = 100
    ):
        """
        Инициализация оптимизатора.

        Args:
            base_areas: Базовые площади объектов, кв.м
                {
                    "education": 2000,
                    "medical": 1230,
                    "sport": 741,
                    "retail_msp": 500
                }
            ranks: Ранги приоритетности (1 = самый высокий)
                {
                    "education": 1,
                    "medical": 2,
                    "sport": 3,
                    "retail_msp": 5
                }
            max_total_area: Максимальная суммарная площадь (ограничение)
            max_n: Максимальное значение N (по умолчанию 100)
        """
        self.base_areas = base_areas
        self.ranks = ranks
        self.max_total_area = max_total_area
        self.max_n = max_n

        # Предрасчет коэффициентов
        self.step_increments = self._calculate_step_increments()
        self.lift_coefficients = self._calculate_lift_coefficients()

        log.info(f"AreaOptimizer initialized: {len(base_areas)} areas, max_total_area={max_total_area}")
        log.debug(f"Step increments: {self.step_increments}")
        log.debug(f"Lift coefficients: {self.lift_coefficients}")

    def _calculate_step_increments(self) -> Dict[str, float]:
        """
        Рассчитывает шаг подъема для каждого объекта.

        Формула 2.20: X_шаг,i = 0.1 × X_баз,i

        Returns:
            {
                "education": 200.0,
                "medical": 123.0,
                "sport": 74.1,
                ...
            }
        """
        step_increments = {
            key: 0.1 * area
            for key, area in self.base_areas.items()
        }

        log.debug(f"Calculated step increments (formula 2.20): {step_increments}")
        return step_increments

    def _calculate_lift_coefficients(self) -> Dict[str, float]:
        """
        Рассчитывает коэффициент подъема для каждого объекта.

        Формула 2.21: K_i = R_i^(-1) = 1 / R_i

        Returns:
            {
                "education": 1.0,    # Ранг 1 → 1/1 = 1.0
                "medical": 0.5,      # Ранг 2 → 1/2 = 0.5
                "sport": 0.333,      # Ранг 3 → 1/3 = 0.333
                ...
            }
        """
        lift_coefficients = {
            key: 1.0 / rank
            for key, rank in self.ranks.items()
        }

        log.debug(f"Calculated lift coefficients (formula 2.21): {lift_coefficients}")
        return lift_coefficients

    def calculate_area_increases(self, n: int) -> Dict[str, float]:
        """
        Рассчитывает приросты площадей для параметра N.

        Формула 2.22: ΔX_i = N × K_i × X_шаг,i

        Args:
            n: Параметр увеличения

        Returns:
            {
                "education": 1000.0,   # для N=5: 5 × 1.0 × 200 = 1000
                "medical": 307.5,      # для N=5: 5 × 0.5 × 123 = 307.5
                ...
            }
        """
        increases = {}

        for key in self.base_areas.keys():
            k_i = self.lift_coefficients[key]
            x_step_i = self.step_increments[key]

            # Формула 2.22
            delta_x_i = n * k_i * x_step_i
            increases[key] = delta_x_i

        log.debug(f"Area increases for N={n} (formula 2.22): {increases}")
        return increases

    def calculate_new_areas(self, n: int) -> Dict[str, float]:
        """
        Рассчитывает новые площади для параметра N.

        Формула 2.23: X_нов,i = X_баз,i + ΔX_i

        Args:
            n: Параметр увеличения

        Returns:
            {
                "education": 3000.0,     # 2000 + 1000
                "medical": 1537.5,       # 1230 + 307.5
                ...
            }
        """
        increases = self.calculate_area_increases(n)

        new_areas = {
            key: self.base_areas[key] + increases[key]
            for key in self.base_areas.keys()
        }

        log.debug(f"New areas for N={n} (formula 2.23): {new_areas}")
        return new_areas

    def optimize(
        self,
        f_social_calculator  # Callable[[Dict[str, float]], float]
    ) -> AreaOptimizationResult:
        """
        Находит оптимальное N методом итеративного поиска.

        Алгоритм:
        1. N = 0 → базовое состояние
        2. Увеличивать N пока площадь ≤ max_total_area
        3. Найти максимальное N с максимальным F_соц
        4. Вернуть результат

        Args:
            f_social_calculator: Функция расчета F_соц
                Принимает: Dict[str, float] (площади)
                Возвращает: float (F_соц)

        Returns:
            AreaOptimizationResult с оптимальным N и результатами
        """
        log.info(f"Starting area optimization (max_total_area={self.max_total_area}, max_n={self.max_n})")

        # Базовое состояние (N=0)
        base_total_area = sum(self.base_areas.values())
        base_f_social = f_social_calculator(self.base_areas)

        log.info(f"Base state: total_area={base_total_area:.0f}, F_social={base_f_social:.4f}")

        # Итеративный поиск оптимального N
        optimal_n = 0
        optimal_areas = self.base_areas.copy()
        optimal_f_social = base_f_social

        trajectory = {0: (base_total_area, base_f_social)}

        for n in range(1, self.max_n + 1):
            # Рассчитать новые площади
            new_areas = self.calculate_new_areas(n)
            total_area = sum(new_areas.values())

            # Проверить ограничение по площади
            if self.max_total_area and total_area > self.max_total_area:
                log.info(f"Total area exceeded limit at N={n} (area={total_area:.0f} > max={self.max_total_area:.0f})")
                break

            # Пересчитать F_соц
            try:
                f_social = f_social_calculator(new_areas)

                trajectory[n] = (total_area, f_social)

                log.debug(f"N={n}: total_area={total_area:.0f}, F_social={f_social:.4f}")

                # Обновить оптимальное решение (всегда берем максимальное N)
                optimal_n = n
                optimal_areas = new_areas
                optimal_f_social = f_social

            except Exception as e:
                log.warning(f"Error calculating for N={n}: {e}")
                break

        # Финальные метрики
        area_increases = self.calculate_area_increases(optimal_n)
        optimal_total_area = sum(optimal_areas.values())

        result = AreaOptimizationResult(
            optimal_n=optimal_n,
            base_areas=self.base_areas.copy(),
            optimized_areas=optimal_areas,
            area_increases=area_increases,
            base_irr=0.0,  # Нет финансового калькулятора
            optimized_irr=0.0,  # Нет финансового калькулятора
            base_f_social=base_f_social,
            optimized_f_social=optimal_f_social,
            iterations=optimal_n,
            trajectory=trajectory
        )

        improvement = (optimal_f_social / base_f_social - 1) * 100 if base_f_social > 0 else 0

        log.info(f"Optimization complete: N={optimal_n}, total_area={optimal_total_area:.0f}, F_social={optimal_f_social:.4f}")
        log.info(f"F_social improvement: {improvement:.1f}%")

        return result

    def get_optimization_trajectory(
        self,
        f_social_calculator,  # Callable[[Dict[str, float]], float]
        max_points: int = 50
    ) -> Dict[int, Tuple[float, float]]:
        """
        Получает траекторию оптимизации (N → total_area, F_соц).

        Полезно для визуализации и анализа.

        Args:
            f_social_calculator: Функция расчета F_соц
            max_points: Максимальное количество точек

        Returns:
            {
                0: (3971, 4.21),   # N=0: area=3971, F_соц=4.21
                5: (7942, 6.85),   # N=5: area=7942, F_соц=6.85
                10: (11913, 9.92), # N=10: area=11913, F_соц=9.92
                ...
            }
        """
        trajectory = {}

        for n in range(0, min(self.max_n + 1, max_points)):
            try:
                areas = self.calculate_new_areas(n)
                total_area = sum(areas.values())
                f_social = f_social_calculator(areas)

                trajectory[n] = (total_area, f_social)
            except Exception as e:
                log.warning(f"Could not calculate point N={n}: {e}")
                break

        return trajectory

