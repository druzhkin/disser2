"""Финансовые ограничения оптимизатора."""

from __future__ import annotations

import logging
from typing import Callable

import numpy as np

from app.finance.schema import CalcRequest
from backend.modules.optimizer.exceptions import OptimizationError

logger = logging.getLogger(__name__)


class FinancialConstraint:
    """Проверяет выполнение финансовых ограничений IRR / NPV."""

    def __init__(
        self,
        min_irr: float = 0.12,
        min_npv: float = 0.0,
        run_model_fn: Callable[[CalcRequest], dict] | None = None,
    ) -> None:
        self.min_irr = min_irr
        self.min_npv = min_npv
        if run_model_fn is None:
            from backend.modules.optimizer.model_runner import run_model as default_runner

            self._run_model = default_runner
        else:
            self._run_model = run_model_fn

    def check(self, x: np.ndarray, inp: CalcRequest) -> float:
        """Возвращает положительное число при соблюдении ограничений."""
        try:
            opt_request = inp.model_copy(deep=True)

            total_residential = x[0] * 0.8
            total_commercial = x[1] * 0.5
            social_share = 1.0 - total_residential - total_commercial

            if social_share < 0:
                logger.debug("social_share=%s < 0, constraint violated", social_share)
                return -1_000.0

            opt_request.mix.residential_share = total_residential
            opt_request.mix.commercial_share = total_commercial
            opt_request.mix.social_share = social_share
            opt_request.mix.sellable_ratio_res = float(np.clip(x[2], 0.5, 1.0))
            opt_request.mix.sellable_ratio_com = float(np.clip(x[3], 0.5, 1.0))
            opt_request.price.residential_per_m2 = inp.price.residential_per_m2 * x[4]
            opt_request.price.commercial_per_m2 = inp.price.commercial_per_m2 * x[5]

            result = self._run_model(opt_request)
            kpi = result.get("kpi", {})

            irr = kpi.get("irr")
            npv_value = kpi.get("npv")

            if irr is None or npv_value is None:
                logger.debug("Missing KPI values, irr=%s npv=%s", irr, npv_value)
                return -1_000.0

            irr_constraint = irr - self.min_irr
            npv_constraint = (npv_value - self.min_npv) / 1_000_000

            return float(min(irr_constraint, npv_constraint))
        except OptimizationError:
            raise
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("Financial constraint failed: %s", exc)
            raise OptimizationError(f"Financial constraint failed: {exc}") from exc


