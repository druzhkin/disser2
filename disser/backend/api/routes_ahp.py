from __future__ import annotations

import glob
import json
import os
from datetime import datetime
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from backend.core.config import Config
from backend.core.logger import get_logger, log_calculation, log_request
from backend.models.ahp import AHPWeights
from backend.models.base import ErrorResponse
from backend.modules.ahp.calculator import AHP_Calculator, parse_csv_comparisons

router = APIRouter(tags=["ahp"])
log = get_logger("routes_ahp")
calculator = AHP_Calculator()


@router.post("/ahp/analyze")
def analyze_ahp(payload: Dict[str, Any]):
    """Анализ методом анализа иерархий."""
    start_time = datetime.now()

    try:
        if not payload:
            raise HTTPException(status_code=400, detail=ErrorResponse(error="No data provided").dict())

        method = payload.get("method", "manual")
        response_data: Dict[str, Any] = {}

        if method == "manual":
            weights_data = payload.get("weights") or {}
            required_keys = ["accessibility", "ecology", "transport", "socialInfra", "economics"]
            missing = [key for key in required_keys if key not in weights_data]
            if missing:
                raise HTTPException(
                    status_code=400,
                    detail=ErrorResponse(error=f"Missing weight: {missing[0]}").dict(),
                )

            weights = AHPWeights(**weights_data)
            result = calculator.calculate_from_weights(weights)
            response_data = result.dict()

        elif method == "csv":
            file_id = payload.get("fileId")
            if not file_id:
                raise HTTPException(
                    status_code=400,
                    detail=ErrorResponse(error="fileId required for CSV method").dict(),
                )

            file_pattern = os.path.join(Config.UPLOAD_DIR, f"{file_id}_*")
            files = glob.glob(file_pattern)
            if not files:
                raise HTTPException(
                    status_code=404,
                    detail=ErrorResponse(error="CSV file not found").dict(),
                )

            with open(files[0], "r", encoding="utf-8") as csv_file:
                matrix = parse_csv_comparisons(csv_file.read())

            result, cr = calculator.calculate_from_matrix(matrix)
            if cr > Config.MAX_CONSISTENCY_RATIO:
                log.warning(f"AHP matrix not consistent: CR = {cr}")
            response_data = result.dict()
        else:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse(error=f"Unknown method: {method}").dict(),
            )

        log_calculation(log, "ahp", payload, response_data)

        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/ahp/analyze", 200, duration, len(json.dumps(response_data).encode()))

        return response_data
    except HTTPException:
        raise
    except ValueError as exc:
        log.error(f"AHP validation error: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/ahp/analyze", 400, duration, 0)
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(error=f"Validation error: {exc}").dict(),
        )
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"AHP analysis error: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/ahp/analyze", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Analysis failed: {exc}").dict(),
        )
