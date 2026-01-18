"""
API Routes: Financial Model
Интеграция воссозданной финансовой модели в API
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging

# Импорт модели
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from models.reconstructed_financial_model import ReconstructedFinancialModel

log = logging.getLogger(__name__)

router = APIRouter(prefix="/fm", tags=["Financial Model"])

# Глобальная модель (singleton)
_model: Optional[ReconstructedFinancialModel] = None


def get_model() -> ReconstructedFinancialModel:
    """Получить экземпляр модели (singleton)"""
    global _model

    if _model is None:
        base_path = Path(__file__).parent.parent

        excel_path = base_path / "data" / "Финмодель JOIS.xlsx"
        structure_path = base_path / "data" / "excel_structure.json"
        blocks_path = base_path / "data" / "blocks.json"

        _model = ReconstructedFinancialModel(
            str(excel_path),
            str(structure_path),
            str(blocks_path)
        )

        log.info("Financial Model initialized")

    return _model


# ==================== SCHEMAS ====================

class FinancialKPIResponse(BaseModel):
    net_profit: float
    irr: float
    npv: float
    llcr: float


class RevenueResponse(BaseModel):
    total: float
    by_period: List[float]


class CAPEXResponse(BaseModel):
    total: float
    by_period: List[float]


class FullResultsResponse(BaseModel):
    kpi: FinancialKPIResponse
    revenue: RevenueResponse
    capex: CAPEXResponse
    net_profit_by_period: List[float]


class RecalculateRequest(BaseModel):
    inputs: Dict[str, float]  # {cell_ref: new_value}


# ==================== ENDPOINTS ====================

@router.get("/kpi", response_model=FinancialKPIResponse)
async def get_kpi():
    """Получить основные KPI проекта"""
    try:
        model = get_model()
        kpi = model.calculate_kpi()

        # Обработать NaN/Inf
        import math
        for key in kpi:
            if isinstance(kpi[key], float) and (math.isnan(kpi[key]) or math.isinf(kpi[key])):
                kpi[key] = 0.0

        return FinancialKPIResponse(
            net_profit=kpi['net_profit'],
            irr=kpi['irr'],
            npv=kpi['npv'],
            llcr=kpi['llcr']
        )

    except Exception as e:
        log.error(f"Error calculating KPI: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/revenue", response_model=RevenueResponse)
async def get_revenue():
    """Получить выручку"""
    try:
        model = get_model()
        revenue = model.calculate_revenue()

        return RevenueResponse(
            total=revenue['total'],
            by_period=revenue['by_period']
        )

    except Exception as e:
        log.error(f"Error calculating revenue: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/capex", response_model=CAPEXResponse)
async def get_capex():
    """Получить CAPEX"""
    try:
        model = get_model()
        capex = model.calculate_capex()

        return CAPEXResponse(
            total=capex['total'],
            by_period=capex['by_period']
        )

    except Exception as e:
        log.error(f"Error calculating CAPEX: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/all", response_model=FullResultsResponse)
async def get_all_results():
    """Получить все результаты расчета"""
    try:
        model = get_model()
        results = model.calculate_all()

        # Обработать NaN/Inf в KPI
        import math
        for key in results['kpi']:
            if isinstance(results['kpi'][key], float) and (math.isnan(results['kpi'][key]) or math.isinf(results['kpi'][key])):
                results['kpi'][key] = 0.0

        return FullResultsResponse(
            kpi=FinancialKPIResponse(**results['kpi']),
            revenue=RevenueResponse(**results['revenue']),
            capex=CAPEXResponse(**results['capex']),
            net_profit_by_period=results['net_profit_by_period']
        )

    except Exception as e:
        log.error(f"Error calculating results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recalculate", response_model=FullResultsResponse)
async def recalculate(request: RecalculateRequest):
    """
    Пересчитать модель с новыми входными параметрами

    Example:
    {
        "inputs": {
            "G19": 130000,  # Площадь жилья
            "G20": 2000     # Площадь коммерции
        }
    }
    """
    try:
        model = get_model()
        results = model.recalculate(request.inputs)

        # Обработать NaN/Inf в KPI
        import math
        for key in results['kpi']:
            if isinstance(results['kpi'][key], float) and (math.isnan(results['kpi'][key]) or math.isinf(results['kpi'][key])):
                results['kpi'][key] = 0.0

        return FullResultsResponse(
            kpi=FinancialKPIResponse(**results['kpi']),
            revenue=RevenueResponse(**results['revenue']),
            capex=CAPEXResponse(**results['capex']),
            net_profit_by_period=results['net_profit_by_period']
        )

    except Exception as e:
        log.error(f"Error recalculating: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/validate")
async def validate_model():
    """
    Валидация точности финмодели
    Сравнивает Python-реализацию с исходным Excel файлом
    """
    try:
        from backend.core.financial_model_validator import FinancialModelValidator

        base_path = Path(__file__).parent.parent
        excel_path = str(base_path / "data" / "Финмодель JOIS.xlsx")
        structure_path = str(base_path / "data" / "excel_structure.json")
        blocks_path = str(base_path / "data" / "blocks.json")

        validator = FinancialModelValidator(excel_path, structure_path, blocks_path)
        report = validator.generate_full_report()

        return {
            "status": "passed" if report["validation_passed"] else "failed",
            "max_error_percent": report["max_error_percent"],
            "total_metrics": report["total_metrics"],
            "passed_metrics": report["passed_metrics"],
            "failed_metrics": report["failed_metrics"],
            "sections": report["sections"],
            "message": "Validation passed (error < 1%)" if report["validation_passed"] else f"Validation failed (error > 1%)"
        }

    except Exception as e:
        log.error(f"Error validating model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cell/{cell_ref}")
async def get_cell_value(cell_ref: str):
    """Получить значение ячейки"""
    try:
        model = get_model()
        value = model.get_cell(cell_ref)

        return {"cell_ref": cell_ref, "value": value}

    except Exception as e:
        log.error(f"Error getting cell {cell_ref}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cache/stats")
async def get_cache_stats():
    """Получить статистику кеша"""
    try:
        model = get_model()

        return {
            "cache_size": len(model.cache),
            "total_formulas": len(model.structure.get('rows', {})),
            "blocks_count": len(model.blocks.get('blocks', []))
        }

    except Exception as e:
        log.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
