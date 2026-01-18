from __future__ import annotations

import json
import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.modules.finance.engine import run_financial_model
from backend.modules.finance.kpi_guard import diagnose_kpi_issues
from backend.modules.finance.validator import compare_with_excel

router = APIRouter(tags=["validation"])
logger = logging.getLogger("validation")


@router.post("/system/validate")
def system_validate():
    """
    Полная системная проверка:

    1. Запускает расчет финансовой модели
    2. Сверяет результаты с Excel
    3. Возвращает KPI и предупреждения
    """
    try:
        input_path = Path("data/inputs/base_project.json")
        if not input_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Input data file not found: {input_path}",
            )

        with input_path.open("r", encoding="utf-8") as source:
            data = json.load(source)

        result = run_financial_model(data)

        try:
            validation = compare_with_excel(result, "data/Финмодель JOIS.xlsx")
        except Exception as exc:  # pragma: no cover - optional excel validation
            logger.warning(f"Excel validation failed: {exc}")
            validation = {"error": "Excel validation unavailable"}

        warnings = diagnose_kpi_issues(result)
        kpi = result.get("kpi", {})
        aggregates = result.get("aggregates", {})

        logger.info(
            "SYSTEM CHECK: IRR=%s, NPV=%s, ΔInfra=%s, ΔHousing=%s",
            f"{kpi.get('irr', 0):.2%}",
            f"{kpi.get('npv', 0):.1f}",
            f"{aggregates.get('delta_infra', 0):.2%}",
            f"{aggregates.get('delta_housing', 0):.2%}",
        )

        return {
            "kpi": kpi,
            "aggregates": aggregates,
            "validation": validation,
            "warnings": warnings,
            "status": "success",
        }
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        logger.error(f"System validation error: {exc}")
        raise HTTPException(
            status_code=500,
            detail={"error": str(exc), "status": "failed"},
        )
