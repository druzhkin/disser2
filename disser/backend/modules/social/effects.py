"""Расчет функции социальных эффектов F_соц (формула 2.19)."""

from typing import Dict, Optional
from dataclasses import dataclass
import logging
from backend.modules.tep.calculator import TepResult
from backend.core.errors import ValidationError

log = logging.getLogger("social_effects")


@dataclass
class NormalizationRanges:
    """Диапазоны для нормализации показателей (из диссертации)."""
    education_min: int = 0
    education_max: int = 2000

    retail_msp_min: int = 0
    retail_msp_max: int = 500

    jobs_min: int = 0
    jobs_max: int = 5000

    sport_min: float = 0.0
    sport_max: float = 5000.0

    medical_min: float = 0.0
    medical_max: float = 3000.0


@dataclass
class SocialEffectComponents:
    """Компоненты социального эффекта (нормализованные в [0, 1])."""
    education_norm: float       # X1 — Учебные места
    retail_msp_norm: float      # X2 — МСП ритейл
    jobs_norm: float            # X3 — Рабочие места
    sport_norm: float           # X4 — Спорт
    medical_norm: float         # X5 — Медицина

    def to_dict(self) -> Dict[str, float]:
        """Преобразование в словарь."""
        return {
            "education": self.education_norm,
            "retail_msp": self.retail_msp_norm,
            "jobs": self.jobs_norm,
            "sport": self.sport_norm,
            "medical": self.medical_norm,
        }


@dataclass
class SocialEffectResult:
    """Результат расчета социального эффекта (формула 2.19)."""
    F_social: float                     # Итоговое значение [0, 1]
    components: SocialEffectComponents  # Компоненты (нормализованные)
    weights: Dict[str, float]           # Использованные веса
    raw_values: Dict[str, float]        # Исходные значения

    def to_dict(self) -> Dict:
        """Преобразование в словарь."""
        return {
            "F_social": round(self.F_social, 4),
            "components": self.components.to_dict(),
            "weights": self.weights,
            "raw_values": self.raw_values,
        }


class SocialEffectCalculator:
    """Расчет функции социальных эффектов F_соц (формула 2.19).

    F = w₁·X₁ⁿᵒʳᵐ + w₂·X₂ⁿᵒʳᵐ + w₃·X₃ⁿᵒʳᵐ + w₄·X₄ⁿᵒʳᵐ + w₅·X₅ⁿᵒʳᵐ
    """

    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        ranges: Optional[NormalizationRanges] = None,
        infrastructure_distances: Optional[Dict[str, int]] = None,
        use_mai_weights: bool = True
    ) -> None:
        """
        Инициализация калькулятора.

        Args:
            weights: Веса критериев (если None - рассчитываются из МАИ)
            ranges: Диапазоны для нормализации
            infrastructure_distances: Расстояния до инфраструктуры в метрах
            use_mai_weights: Использовать МАИ для расчета весов
        """
        if weights is None:
            from backend.modules.social.ahp_weights import AHPWeightsCalculator
            
            if use_mai_weights and infrastructure_distances:
                # Использовать МАИ с реальными расстояниями
                ahp_calculator = AHPWeightsCalculator(use_neo4j=True)
                weights = ahp_calculator.calculate_weights(
                    plot_infrastructure=infrastructure_distances,
                    use_library=True
                )
                log.info(f"Using MAI weights from library: {weights}")
            else:
                # Fallback на дефолтные веса
                weights = AHPWeightsCalculator.get_default_weights()
                log.info("Using default weights (MAI disabled or no distances)")

        self.weights = weights
        self.ranges = ranges or NormalizationRanges()
        self.infrastructure_distances = infrastructure_distances or {}

        # Валидация весов
        self._validate_weights()

    def _validate_weights(self) -> None:
        """Проверка корректности весов."""
        required_keys = {"education", "retail_msp", "jobs", "sport", "medical"}
        if not required_keys.issubset(self.weights.keys()):
            raise ValidationError(
                f"Missing weights. Required: {required_keys}, got: {set(self.weights.keys())}"
            )

        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            raise ValidationError(f"Weights sum must be 1.0, got {total:.2f}")

    def calculate(self, tep_result: TepResult) -> SocialEffectResult:
        """
        Расчет социального эффекта (формула 2.19).

        Args:
            tep_result: Результат расчета ТЭП

        Returns:
            Результат расчета F_соц
        """
        # Извлечь исходные значения
        raw_values = self._extract_raw_values(tep_result)

        # Нормализовать
        components = self._normalize(raw_values)

        # Рассчитать взвешенную сумму
        F_social = (
            self.weights["education"] * components.education_norm +
            self.weights["retail_msp"] * components.retail_msp_norm +
            self.weights["jobs"] * components.jobs_norm +
            self.weights["sport"] * components.sport_norm +
            self.weights["medical"] * components.medical_norm
        )

        return SocialEffectResult(
            F_social=F_social,
            components=components,
            weights=self.weights,
            raw_values=raw_values
        )

    def _extract_raw_values(self, tep_result: TepResult) -> Dict[str, float]:
        """Извлечь исходные значения из TepResult (5 показателей из табл. 2.10)."""
        return {
            "education": float(
                tep_result.social_infra.school_places +
                tep_result.social_infra.kindergarten_places
            ),
            "retail_msp": float(tep_result.jobs.retail_msp_count),
            "jobs": float(tep_result.jobs.total),
            "sport": tep_result.social_infra.sport_area,
            "medical": tep_result.social_infra.medical_area,
        }

    def _normalize(self, raw_values: Dict[str, float]) -> SocialEffectComponents:
        """Нормализовать значения в диапазон [0, 1]."""
        return SocialEffectComponents(
            education_norm=self._normalize_value(
                raw_values["education"],
                self.ranges.education_min,
                self.ranges.education_max
            ),
            retail_msp_norm=self._normalize_value(
                raw_values["retail_msp"],
                self.ranges.retail_msp_min,
                self.ranges.retail_msp_max
            ),
            jobs_norm=self._normalize_value(
                raw_values["jobs"],
                self.ranges.jobs_min,
                self.ranges.jobs_max
            ),
            sport_norm=self._normalize_value(
                raw_values["sport"],
                self.ranges.sport_min,
                self.ranges.sport_max
            ),
            medical_norm=self._normalize_value(
                raw_values["medical"],
                self.ranges.medical_min,
                self.ranges.medical_max
            ),
        )

    @staticmethod
    def _normalize_value(value: float, min_val: float, max_val: float) -> float:
        """Нормализовать значение в [0, 1] с clamping."""
        if max_val == min_val:
            return 0.0

        normalized = (value - min_val) / (max_val - min_val)

        # Clamp to [0, 1]
        return max(0.0, min(1.0, normalized))

