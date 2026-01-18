"""Валидация входных данных перед оптимизацией."""

from app.finance.schema import CalcRequest
from backend.modules.optimizer.exceptions import OptimizationError


def validate_optimization_input(inp: CalcRequest) -> None:
    """Базовая валидация данных CalcRequest."""
    if inp.site.area_ga <= 0:
        raise OptimizationError("site.area_ga must be > 0")

    share_sum = (
        inp.mix.residential_share + inp.mix.commercial_share + inp.mix.social_share
    )
    if not 0.99 <= share_sum <= 1.01:
        raise OptimizationError("Сумма долей mix должна быть в пределах 1.0 ± 0.01")

    if inp.mix.sellable_ratio_res <= 0 or inp.mix.sellable_ratio_com <= 0:
        raise OptimizationError("Sellable ratios должны быть > 0")

    if inp.price.residential_per_m2 <= 0 or inp.price.commercial_per_m2 <= 0:
        raise OptimizationError("Цена за м² должна быть > 0")

    if inp.calendar.horizon_periods < 3:
        raise OptimizationError("Horizon_periods must be >= 3")


