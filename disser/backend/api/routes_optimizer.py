"""API routes для оптимизации площадей (BalanceOptimizer с FM)."""

from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from backend.core.logger import get_logger
from backend.modules.optimizer.balance_optimizer_with_fm import BalanceOptimizerWithFM

router = APIRouter(tags=["optimizer"])
log = get_logger("routes_optimizer")


@router.post("/optimizer/balance")
def optimize_balance(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
    convergence_threshold: float = 0.001,
    max_iterations: int = 100,
    delta_s: float = 500.0,  # Увеличен шаг для заметных изменений
    land_use_coeff: float = 0.7,
    use_financial_model: bool = False,  # Временно отключена FM для быстрого тестирования
) -> Dict[str, Any]:
    """
    Оптимизация площадей по формулам 2.20-2.23 с финансовой моделью.

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки [1.0, 5.0]
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]
        convergence_threshold: Порог сходимости ε
        max_iterations: Макс число итераций
        delta_s: Шаг увеличения площади (м²)
        land_use_coeff: Коэффициент использования земли
        use_financial_model: Использовать воссозданную FM для расчетов KPI

    Returns:
        Результат оптимизации с базовым и оптимизированным сценариями
    """
    try:
        log.info(
            "Balance optimization: area=%.1f ga, density=%.1f, pop=%d, use_fm=%s",
            land_area_ga,
            density,
            population,
            use_financial_model,
        )

        # Создать оптимизатор с FM
        optimizer = BalanceOptimizerWithFM(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            non_residential_ratio=non_residential_ratio,
            convergence_threshold=convergence_threshold,
            max_iterations=max_iterations,
            delta_s=delta_s,
            land_use_coeff=land_use_coeff,
            use_financial_model=use_financial_model,
        )

        # Выполнить оптимизацию
        result = optimizer.optimize()

        log.info(
            "Optimization completed: iterations=%d, improvement=%.1f%%",
            result.total_iterations,
            result.f_social_improvement_percent,
        )

        # Построить ответ
        response = {
            "base_scenario": {
                "name": result.base_scenario.name,
                "f_social": round(result.base_scenario.f_social, 4),
                "areas": {
                    "education": round(result.base_scenario.education_area, 2),
                    "medical": round(result.base_scenario.medical_area, 2),
                    "sport": round(result.base_scenario.sport_area, 2),
                    "retail": round(result.base_scenario.retail_area, 2),
                    "jobs": round(result.base_scenario.jobs_area, 2),
                },
                "total_area_used": round(result.base_scenario.total_area_used, 2),
                "land_use_percent": round(result.base_scenario.land_use_percent, 2),
            },
            "optimized_scenario": {
                "name": result.optimized_scenario.name,
                "f_social": round(result.optimized_scenario.f_social, 4),
                "areas": {
                    "education": round(result.optimized_scenario.education_area, 2),
                    "medical": round(result.optimized_scenario.medical_area, 2),
                    "sport": round(result.optimized_scenario.sport_area, 2),
                    "retail": round(result.optimized_scenario.retail_area, 2),
                    "jobs": round(result.optimized_scenario.jobs_area, 2),
                },
                "total_area_used": round(result.optimized_scenario.total_area_used, 2),
                "land_use_percent": round(result.optimized_scenario.land_use_percent, 2),
            },
            "improvement": {
                "absolute": round(result.f_social_improvement_abs, 4),
                "percent": round(result.f_social_improvement_percent, 2),
            },
            "algorithm": {
                "total_iterations": result.total_iterations,
                "convergence_achieved": result.convergence_achieved,
                "ranks": result.ranks,
                "priority_coefficients": {
                    k: round(v, 3)
                    for k, v in result.priority_coefficients.items()
                },
            },
            "iterations": [
                {
                    "iteration": step.iteration,
                    "f_social": round(step.f_social, 4),
                    "total_area": round(step.total_area_used, 2),
                }
                for step in result.iterations
            ],
        }

        # Добавить финансовые KPI если FM доступна
        if use_financial_model and hasattr(result, 'financial_kpi'):
            response["financial_kpi"] = {
                "base": {
                    "npv": round(result.financial_kpi["base"].get("npv", 0.0), 2),
                    "irr": round(result.financial_kpi["base"].get("irr", 0.0) * 100, 2),
                    "net_profit": round(result.financial_kpi["base"].get("net_profit", 0.0), 2),
                },
                "optimized": {
                    "npv": round(result.financial_kpi["optimized"].get("npv", 0.0), 2),
                    "irr": round(result.financial_kpi["optimized"].get("irr", 0.0) * 100, 2),
                    "net_profit": round(result.financial_kpi["optimized"].get("net_profit", 0.0), 2),
                },
                "improvement": {
                    "npv_delta": round(result.financial_kpi.get("improvement_npv", 0.0), 2),
                    "irr_delta": round(result.financial_kpi.get("improvement_irr", 0.0) * 100, 2),
                },
            }

        return response

    except Exception as exc:
        log.error("Optimization error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))
