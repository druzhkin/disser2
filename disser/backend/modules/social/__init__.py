"""Модуль расчета социальных эффектов."""

from backend.modules.social.effects import (
    SocialEffectCalculator,
    NormalizationRanges,
    SocialEffectComponents,
    SocialEffectResult,
)
from backend.modules.social.ahp_weights import AHPWeightsCalculator

__all__ = [
    "SocialEffectCalculator",
    "NormalizationRanges",
    "SocialEffectComponents",
    "SocialEffectResult",
    "AHPWeightsCalculator",
]

