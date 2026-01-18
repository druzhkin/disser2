"""
API endpoints для управления параметрами участка КРТ.
"""

import logging
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from backend.models.site_surroundings import (
    DEFAULT_SITE_SURROUNDINGS,
    SiteSurroundings,
)

router = APIRouter()
log = logging.getLogger(__name__)


@router.get("/site/surroundings/default")
def get_default_surroundings() -> Dict[str, Any]:
    """
    Получить дефолтные значения оценки окружения участка.

    Returns:
        Структура с весами и отметками о наличии
    """
    return DEFAULT_SITE_SURROUNDINGS.to_dict()


@router.post("/site/surroundings/calculate")
def calculate_surroundings_score(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Рассчитать балл окружения участка с учетом пользовательских отметок.

    Args:
        data: Структура с зонами и отметками о наличии

    Returns:
        Рассчитанный балл и детали

    Example request:
    ```json
    {
      "zones": {
        "5min": {
          "name": "До 5 минут пешей доступности",
          "weight": 0.6,
          "score": 1.6,
          "categories": {"education": 0.5, "medical": 0.3, ...},
          "availability": {"education": true, "medical": false, ...}
        },
        ...
      }
    }
    ```
    """
    try:
        surroundings = SiteSurroundings.from_dict(data)
        result = surroundings.to_dict()

        log.info(f"Calculated surroundings score: {result['total_score']}")
        return result

    except Exception as exc:
        log.error(f"Error calculating surroundings score: {exc}")
        raise HTTPException(status_code=400, detail=str(exc))


@router.patch("/site/surroundings/availability")
def update_availability(
    zone: str,  # "5min", "10min", "15min"
    category: str,  # "education", "medical", "sport", "retail", "jobs"
    available: bool,  # true/false
) -> Dict[str, Any]:
    """
    Обновить отметку о наличии объекта в зоне.

    Args:
        zone: Зона удаленности (5min, 10min, 15min)
        category: Категория объекта
        available: Наличие объекта

    Returns:
        Обновленная структура окружения

    Example:
    ```
    PATCH /api/site/surroundings/availability?zone=5min&category=education&available=true
    ```
    """
    if zone not in ["5min", "10min", "15min"]:
        raise HTTPException(status_code=400, detail="Invalid zone")

    if category not in ["education", "medical", "sport", "retail", "jobs"]:
        raise HTTPException(status_code=400, detail="Invalid category")

    # Создать копию дефолтных значений
    surroundings = SiteSurroundings()

    # Обновить availability
    zone_obj = getattr(surroundings, f"zone_{zone}")
    setattr(zone_obj.availability, category, available)

    result = surroundings.to_dict()

    log.info(
        f"Updated availability: zone={zone}, category={category}, available={available}"
    )
    return result


@router.get("/site/surroundings/availability-summary")
def get_availability_summary() -> Dict[str, Dict[str, bool]]:
    """
    Получить сводку о наличии объектов по зонам.

    Returns:
        Словарь {зона: {категория: наличие}}

    Example response:
    ```json
    {
      "5min": {
        "education": false,
        "medical": false,
        "sport": false,
        "retail": false,
        "jobs": false
      },
      "10min": {...},
      "15min": {
        "education": true,
        "medical": true,
        "sport": true,
        "retail": true,
        "jobs": true
      }
    }
    ```
    """
    return DEFAULT_SITE_SURROUNDINGS.get_availability_summary()

