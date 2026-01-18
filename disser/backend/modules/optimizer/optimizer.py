"""Многокритериальный оптимизатор SLSQP."""

from __future__ import annotations

import logging
from typing import Dict

import numpy as np
from scipy.optimize import minimize

from app.finance.schema import CalcRequest
from backend.core.optimization_config import (
    InfrastructureDistribution,
    OptimizationBounds,
    SocialEffectWeights,
)
from backend.modules.optimizer.constraints import FinancialConstraint
from backend.modules.optimizer.exceptions import OptimizationError
from backend.modules.optimizer.model_runner import run_model
from backend.modules.optimizer.social_effect import SocialEffectCalculator
from backend.modules.optimizer.validation import validate_optimization_input

logger = logging.getLogger(__name__)


class ProjectOptimizer:
    """Инкапсулирует бизнес-логику оптимизации проекта."""

    def __init__(
        self,
        social_calc: SocialEffectCalculator,
        constraint: FinancialConstraint,
        bounds: OptimizationBounds,
    ) -> None:
        self.social_calc = social_calc
        self.constraint = constraint
        self.bounds = bounds

    def _initial_vector(self, inp: CalcRequest) -> np.ndarray:
        return np.array(
            [
                inp.mix.residential_share / 0.8,
                inp.mix.commercial_share / 0.5,
                inp.mix.sellable_ratio_res,
                inp.mix.sellable_ratio_com,
                1.0,
                1.0,
            ],
            dtype=float,
        )

    def _bounds(self) -> tuple[tuple[float, float], ...]:
        b = self.bounds
        return (
            (b.residential_min, b.residential_max),
            (b.commercial_min, b.commercial_max),
            (b.sellable_min, b.sellable_max),
            (b.sellable_min, b.sellable_max),
            (b.price_min, b.price_max),
            (b.price_min, b.price_max),
        )

    def _objective(self, x: np.ndarray, inp: CalcRequest) -> float:
        f_soc = self.social_calc.calculate(x, inp.site.area_ga)
        return -f_soc

    def _apply_solution(self, inp: CalcRequest, optimal: np.ndarray) -> CalcRequest:
        req = inp.model_copy(deep=True)
        req.mix.residential_share = float(optimal[0] * 0.8)
        req.mix.commercial_share = float(optimal[1] * 0.5)
        req.mix.social_share = 1.0 - req.mix.residential_share - req.mix.commercial_share
        req.mix.sellable_ratio_res = float(optimal[2])
        req.mix.sellable_ratio_com = float(optimal[3])
        req.price.residential_per_m2 = inp.price.residential_per_m2 * float(optimal[4])
        req.price.commercial_per_m2 = inp.price.commercial_per_m2 * float(optimal[5])
        return req

    def optimize(self, inp: CalcRequest) -> Dict[str, object]:
        validate_optimization_input(inp)

        x0 = self._initial_vector(inp)
        bounds = self._bounds()
        constraint = {"type": "ineq", "fun": lambda x: self.constraint.check(x, inp)}

        result = minimize(
            lambda x: self._objective(x, inp),
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=[constraint],
            options={"maxiter": 150, "ftol": 1e-6},
        )

        if not result.success:
            logger.error("Optimization failed: %s", result.message)
            raise OptimizationError(f"Optimization failed: {result.message}")

        optimal_params = result.x
        final_request = self._apply_solution(inp, optimal_params)
        final_result = run_model(final_request)

        x_before = x0
        x_after = optimal_params
        site_area = inp.site.area_ga

        f_soc_before = self.social_calc.calculate(x_before, site_area)
        f_soc_after = self.social_calc.calculate(x_after, site_area)

        def _residential_area(vector: np.ndarray) -> float:
            return float(vector[0] * 0.8 * site_area)

        def _commercial_area(vector: np.ndarray) -> float:
            return float(vector[1] * 0.5 * site_area)

        def _social_area(vector: np.ndarray) -> float:
            return float((1.0 - vector[0] * 0.8 - vector[1] * 0.5) * site_area)

        response = {
            "optimization_status": "success",
            "optimal_parameters": {
                "residential_share": round(final_request.mix.residential_share, 3),
                "commercial_share": round(final_request.mix.commercial_share, 3),
                "social_share": round(final_request.mix.social_share, 3),
                "sellable_ratio_res": round(final_request.mix.sellable_ratio_res, 3),
                "sellable_ratio_com": round(final_request.mix.sellable_ratio_com, 3),
                "price_res_per_m2": round(final_request.price.residential_per_m2, 0),
                "price_com_per_m2": round(final_request.price.commercial_per_m2, 0),
            },
            "social_effect": {
                "F_soc_before": round(f_soc_before, 2),
                "F_soc_after": round(f_soc_after, 2),
                "delta_F_soc": round(f_soc_after - f_soc_before, 2),
            },
            "areas": {
                "residential_before_ga": round(_residential_area(x_before), 2),
                "residential_after_ga": round(_residential_area(x_after), 2),
                "commercial_before_ga": round(_commercial_area(x_before), 2),
                "commercial_after_ga": round(_commercial_area(x_after), 2),
                "social_before_ga": round(_social_area(x_before), 2),
                "social_after_ga": round(_social_area(x_after), 2),
                "delta_residential": round(
                    _residential_area(x_after) - _residential_area(x_before), 2
                ),
                "delta_social": round(
                    _social_area(x_after) - _social_area(x_before), 2
                ),
            },
            "results": final_result,
            "optimization_info": {
                "converged": bool(result.success),
                "iterations": int(result.nit),
                "objective_value": float(result.fun),
            },
        }

        return response


def optimize_project(inp: CalcRequest) -> Dict[str, object]:
    """Фасадный метод для запуска оптимизации."""
    optimizer = ProjectOptimizer(
        social_calc=SocialEffectCalculator(
            weights=SocialEffectWeights(),
            distribution=InfrastructureDistribution(),
        ),
        constraint=FinancialConstraint(),
        bounds=OptimizationBounds(),
    )
    return optimizer.optimize(inp)


__all__ = ["ProjectOptimizer", "optimize_project"]


