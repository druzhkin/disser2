"""Конфигурация параметров оптимизатора проектов."""

from dataclasses import dataclass


@dataclass(slots=True)
class SocialEffectWeights:
    schools: float = 0.3
    kindergartens: float = 0.25
    sport: float = 0.25
    clinics: float = 0.2


@dataclass(slots=True)
class InfrastructureDistribution:
    schools: float = 0.3
    kindergartens: float = 0.25
    sport: float = 0.25
    clinics: float = 0.2


@dataclass(slots=True)
class OptimizationBounds:
    residential_min: float = 0.3
    residential_max: float = 1.0
    commercial_min: float = 0.1
    commercial_max: float = 1.0
    sellable_min: float = 0.5
    sellable_max: float = 1.0
    price_min: float = 0.8
    price_max: float = 1.5


