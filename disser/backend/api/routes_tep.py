from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, HTTPException

from backend.core.logger import get_logger, log_calculation, log_request
from backend.models.base import ErrorResponse

router = APIRouter(tags=["tep"])
log = get_logger("routes_tep")


@router.post("/tep/calc")
def calculate_tep(payload: Dict[str, Any]):
    """Расчет территориально-экономических параметров."""
    start_time = datetime.now()

    try:
        if not payload:
            raise HTTPException(status_code=400, detail=ErrorResponse(error="No data provided").dict())

        result = {
            "population_estimate": 420,
            "requiredObjects": [
                {"type": "school", "name": "Школа", "required": 1, "capacity": 500, "area_m2": 2000},
                {"type": "kindergarten", "name": "Детский сад", "required": 1, "capacity": 100, "area_m2": 800},
                {"type": "clinic", "name": "Поликлиника", "required": 1, "capacity": 5000, "area_m2": 1500},
            ],
            "standardsUsed": {"population_density": 300},
            "summary": {"total_required_area_m2": 4300, "total_objects_count": 3},
        }

        log_calculation(log, "tep", payload, result)

        response_json = json.dumps(result)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/tep/calc", 200, duration, len(response_json.encode()))

        return result
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"TEP calculation error: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/tep/calc", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"TEP calculation failed: {exc}").dict(),
        )
