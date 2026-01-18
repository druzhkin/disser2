from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, HTTPException

from backend.core.logger import get_logger, log_request
from backend.models.base import ErrorResponse
from backend.modules.map.service import map_service

router = APIRouter(tags=["map"])
log = get_logger("routes_map")


@router.post("/map/nearby")
def get_nearby_infrastructure(payload: Dict[str, Any]):
    """Получить инфраструктуру рядом с точкой."""
    start_time = datetime.now()

    try:
        if not payload:
            raise HTTPException(status_code=400, detail=ErrorResponse(error="No data provided").dict())

        latitude = payload.get("latitude") or payload.get("lat")
        longitude = payload.get("longitude") or payload.get("lng")
        if latitude is None or longitude is None:
            raise HTTPException(status_code=400, detail=ErrorResponse(error="Coordinates required").dict())

        radius_km = float(payload.get("radiusKm", 2.0))

        infrastructure = map_service.find_nearby_infrastructure(
            float(latitude),
            float(longitude),
            radius_km,
        )

        response_data = {
            "infrastructure": infrastructure,
            "count": len(infrastructure),
            "radiusKm": radius_km,
            "center": {"lat": float(latitude), "lng": float(longitude)},
        }

        log.info(f"Nearby infrastructure search: {len(infrastructure)} objects found within {radius_km}km")

        response_json = json.dumps(response_data)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/map/nearby", 200, duration, len(response_json.encode()))

        return response_data
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"Map search error: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/map/nearby", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Map search failed: {exc}").dict(),
        )
