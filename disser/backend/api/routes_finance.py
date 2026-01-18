from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from backend.core.logger import get_logger
from backend.models.finance import ProjectData
from backend.modules.finance.engine import run_full_model

router = APIRouter(tags=["finance"])
log = get_logger("routes_finance")


def _project_to_engine_payload(project: ProjectData) -> Dict[str, Any]:
    return {
        "project": {
            "name": project.name or "API Request",
            "site_area_ha": project.site_area_ha,
            "far": project.far,
            "structure": project.structure,
            "sellable_coef": project.sellable_coef,
            "duration_q": project.duration_q,
        },
        "economics": {
            "price_per_m2": project.price_per_m2,
            "cost_per_m2": project.cost_per_m2,
            "infra_cost_per_m2": project.infra_cost_per_m2,
            "discount_rate_annual": project.discount_rate_annual,
        },
        "schedule": project.schedule or {},
        "financing": project.financing or {},
    }


@router.post("/finance/calc")
def calc_financial_model(request: ProjectData):
    """Расчёт финансовой модели."""
    try:
        log.info("Finance calculation started for FAR=%s", request.far)
        engine_input = _project_to_engine_payload(request)
        result = run_full_model(input_data=engine_input)
        log.info("Finance calc completed: NPV=%s", result.get("kpi", {}).get("npv"))
        return result
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error("Finance calculation error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/finance/calc-with-social")
def calculate_with_social(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
) -> Dict[str, Any]:
    """
    Расчет ТЭП + F_соц (демонстрация интеграции).

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки [1.0, 5.0]
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]

    Returns:
        Dict с ТЭП и F_соц
    """
    try:
        from backend.modules.tep import TepCalculator, TepInput
        from backend.modules.social import SocialEffectCalculator

        log.info(
            "TEP+Social calc: area=%.1f ga, density=%.1f, pop=%d",
            land_area_ga,
            density,
            population,
        )

        # 1. Рассчитать ТЭП
        tep_input = TepInput(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            non_residential_ratio=non_residential_ratio,
        )
        tep_calc = TepCalculator()
        tep_result = tep_calc.calculate(tep_input)

        # 2. Рассчитать F_соц (с default весами)
        social_calc = SocialEffectCalculator()
        social_result = social_calc.calculate(tep_result)

        log.info("TEP+Social calc completed: F_social=%.3f", social_result.F_social)

        # 3. Вернуть результат
        return {
            "tep": tep_result.to_dict(),
            "social": social_result.to_dict(),
            "f_social": social_result.F_social,
        }
    except Exception as exc:
        log.error("TEP+Social calculation error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))
