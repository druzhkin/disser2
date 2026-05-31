"""
API routes для оптимизации с МАИ и алгоритмом площадей.

Новый endpoint с поддержкой:
- Веса МАИ на основе расстояний до инфраструктуры
- Алгоритм увеличения площадей (формулы 2.20-2.23)
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.core.logger import get_logger
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer

router = APIRouter(tags=["optimization"])
log = get_logger("routes_optimization_new")


class InfrastructureDistances(BaseModel):
    """Расстояния до объектов инфраструктуры (в метрах)."""
    school_distance_m: int = Field(800, description="Расстояние до школы (м)")
    clinic_distance_m: int = Field(1500, description="Расстояние до поликлиники (м)")
    sport_distance_m: int = Field(2000, description="Расстояние до спортивных объектов (м)")
    retail_distance_m: Optional[int] = Field(None, description="Расстояние до ритейла (м)")
    office_distance_m: Optional[int] = Field(None, description="Расстояние до офисов (м)")


class OptimizationRequest(BaseModel):
    """Запрос на оптимизацию."""
    land_area_ga: float = Field(..., description="Площадь участка (га)", gt=0)
    density: float = Field(..., description="Плотность застройки [1.0, 5.0]", ge=1.0, le=5.0)
    population: int = Field(..., description="Количество жителей", gt=0)

    # Опциональные параметры
    non_residential_ratio: float = Field(0.15, description="Доля нежилой [0, 0.5]", ge=0, le=0.5)
    land_use_coeff: float = Field(0.7, description="Коэффициент использования земли", ge=0.1, le=1.0)

    # Новые параметры для МАИ и алгоритма площадей
    use_mai_weights: bool = Field(False, description="Использовать веса МАИ")
    use_area_optimization: bool = Field(False, description="Использовать алгоритм увеличения площадей")
    infrastructure_distances: Optional[InfrastructureDistances] = Field(None, description="Расстояния до инфраструктуры")
    max_total_area: Optional[float] = Field(None, description="Максимальная площадь социальных объектов (м²)")


@router.post("/optimization/run")
def run_optimization(request: OptimizationRequest) -> Dict[str, Any]:
    """
    Запуск оптимизации с поддержкой МАИ и алгоритма площадей.

    Args:
        request: Параметры оптимизации

    Returns:
        {
            "status": "success",
            "base_scenario": {...},
            "optimized_scenario": {...},
            "optimization_metrics": {...}
        }
    """
    try:
        log.info(
            "Optimization request: area=%.1f га, density=%.1f, pop=%d, MAI=%s, AreaAlg=%s",
            request.land_area_ga,
            request.density,
            request.population,
            request.use_mai_weights,
            request.use_area_optimization,
        )

        # Подготовить infrastructure_distances
        infra_distances = {}
        if request.infrastructure_distances:
            infra_distances = {
                "school_distance_m": request.infrastructure_distances.school_distance_m,
                "clinic_distance_m": request.infrastructure_distances.clinic_distance_m,
                "sport_distance_m": request.infrastructure_distances.sport_distance_m,
            }
            if request.infrastructure_distances.retail_distance_m:
                infra_distances["retail_distance_m"] = request.infrastructure_distances.retail_distance_m
            if request.infrastructure_distances.office_distance_m:
                infra_distances["office_distance_m"] = request.infrastructure_distances.office_distance_m

        # Создать оптимизатор
        optimizer = BalanceOptimizer(
            land_area_ga=request.land_area_ga,
            density=request.density,
            population=request.population,
            non_residential_ratio=request.non_residential_ratio,
            land_use_coeff=request.land_use_coeff,
            infrastructure_distances=infra_distances if infra_distances else None,
            use_mai_weights=request.use_mai_weights,
        )

        # Выбрать метод оптимизации
        if request.use_area_optimization:
            # Новый алгоритм увеличения площадей (формулы 2.20-2.23)
            result = optimizer.optimize_with_area_algorithm(
                max_total_area=request.max_total_area
            )

            # Преобразовать результат в формат API
            response = {
                "status": "success",
                "base_scenario": {
                    "areas": {
                        "education": round(result["base_areas"]["education"], 2),
                        "medical": round(result["base_areas"]["medical"], 2),
                        "sport": round(result["base_areas"]["sport"], 2),
                        "retail_msp": round(result["base_areas"]["retail_msp"], 2),
                    },
                    "f_social": round(result["base_f_social"], 4),
                },
                "optimized_scenario": {
                    "areas": {
                        "education": round(result["optimized_areas"]["education"], 2),
                        "medical": round(result["optimized_areas"]["medical"], 2),
                        "sport": round(result["optimized_areas"]["sport"], 2),
                        "retail_msp": round(result["optimized_areas"]["retail_msp"], 2),
                    },
                    "area_increases": {
                        "education": round(result["area_increases"]["education"], 2),
                        "medical": round(result["area_increases"]["medical"], 2),
                        "sport": round(result["area_increases"]["sport"], 2),
                        "retail_msp": round(result["area_increases"]["retail_msp"], 2),
                    },
                    "f_social": round(result["optimized_f_social"], 4),
                },
                "optimization_metrics": {
                    "optimal_n": result["optimal_n"],
                    "f_social_growth": round(result["f_social_growth"], 4),
                    "iterations": result["iterations"],
                    "mai_weights_used": request.use_mai_weights,
                    "area_algorithm_used": True,
                    "ranks": result.get("ranks", {}),
                },
            }

        else:
            # Старый алгоритм (формулы 2.15-2.19)
            opt_result = optimizer.optimize()

            response = {
                "status": "success",
                "base_scenario": {
                    "areas": {
                        "education": round(opt_result.base_scenario.education_area, 2),
                        "medical": round(opt_result.base_scenario.medical_area, 2),
                        "sport": round(opt_result.base_scenario.sport_area, 2),
                        "retail_msp": round(opt_result.base_scenario.retail_area, 2),
                    },
                    "f_social": round(opt_result.base_scenario.f_social, 4),
                },
                "optimized_scenario": {
                    "areas": {
                        "education": round(opt_result.optimized_scenario.education_area, 2),
                        "medical": round(opt_result.optimized_scenario.medical_area, 2),
                        "sport": round(opt_result.optimized_scenario.sport_area, 2),
                        "retail_msp": round(opt_result.optimized_scenario.retail_area, 2),
                    },
                    "f_social": round(opt_result.optimized_scenario.f_social, 4),
                },
                "optimization_metrics": {
                    "optimal_n": 0,  # Старый алгоритм не использует N
                    "f_social_growth": round(
                        opt_result.optimized_scenario.f_social / opt_result.base_scenario.f_social, 4
                    ),
                    "iterations": opt_result.total_iterations,
                    "mai_weights_used": request.use_mai_weights,
                    "area_algorithm_used": False,
                    "ranks": opt_result.ranks,
                },
            }

        log.info(
            "Optimization completed: F_соц %.4f → %.4f (%.1f%%)",
            response["base_scenario"]["f_social"],
            response["optimized_scenario"]["f_social"],
            (response["optimization_metrics"]["f_social_growth"] - 1) * 100,
        )

        return response

    except Exception as exc:
        log.error("Optimization error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/optimization/health")
def health_check() -> Dict[str, str]:
    """Проверка работоспособности API."""
    return {"status": "ok", "message": "Optimization API is ready"}


