"""Расчёт социального эффекта F_soc."""

from __future__ import annotations

import numpy as np

from backend.core.optimization_config import (
    InfrastructureDistribution,
    SocialEffectWeights,
)
from backend.modules.optimizer.exceptions import OptimizationError


class SocialEffectCalculator:
    """Отвечает за расчёт социального эффекта по площадям инфраструктуры."""

    def __init__(
        self,
        weights: SocialEffectWeights,
        distribution: InfrastructureDistribution,
    ) -> None:
        self.weights = weights
        self.distribution = distribution

    def calculate(self, x: np.ndarray, site_area_ga: float) -> float:
        """Расчёт F_soc с документированной формулой."""
        if site_area_ga <= 0:
            raise OptimizationError("site_area_ga must be > 0 for social effect")

        try:
            residential_share = x[0] * 0.8
            commercial_share = x[1] * 0.5
            social_share = 1.0 - residential_share - commercial_share

            if social_share < 0:
                raise OptimizationError("social_share became negative")

            social_area_ga = social_share * site_area_ga
            schools_area = social_area_ga * self.distribution.schools
            kindergartens_area = social_area_ga * self.distribution.kindergartens
            sport_area = social_area_ga * self.distribution.sport
            clinics_area = social_area_ga * self.distribution.clinics

            f_soc = (
                self.weights.schools * schools_area
                + self.weights.kindergartens * kindergartens_area
                + self.weights.sport * sport_area
                + self.weights.clinics * clinics_area
            )
            return float(f_soc)
        except (IndexError, ValueError) as exc:
            raise OptimizationError(f"Social effect calculation failed: {exc}") from exc


