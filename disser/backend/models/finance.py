from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from .project import StructureBlock


class ProjectData(BaseModel):
    """Единая схема входных данных для финансовой модели."""

    name: Optional[str] = Field(None, description="Название проекта")
    site_area_ha: float = Field(..., description="Площадь участка, га")
    far: float = Field(..., description="Плотность застройки (FAR)")
    structure: Dict[str, float] = Field(..., description="Доли назначения (res/com/soc)")
    sellable_coef: Dict[str, float] = Field(..., description="Коэффициенты продаваемости")
    price_per_m2: Dict[str, float] = Field(..., description="Цены на м²")
    cost_per_m2: float = Field(..., description="Стоимость строительства на м²")
    infra_cost_per_m2: float = Field(..., description="Стоимость инфраструктуры на м²")
    discount_rate_annual: float = Field(0.12, description="Годовая ставка дисконтирования")
    duration_q: int = Field(20, description="Горизонт расчёта (кварталы)")
    schedule: Optional[Dict[str, Any]] = Field(
        default=None, description="Переопределение графиков строительства/продаж"
    )
    financing: Optional[Dict[str, Any]] = Field(
        default=None, description="Параметры финансирования"
    )


class CashflowRow(BaseModel):
    """Строка денежного потока"""
    period: int = Field(..., ge=0)
    revenue: float
    capex: float
    opex: float
    tax: float
    fcf: float


class FinanceKPI(BaseModel):
    """Ключевые показатели эффективности"""
    npv: float
    irrAnnual: float
    paybackQuarters: int = Field(..., ge=0)
    roiPct: float


class FinanceResult(BaseModel):
    """Результат финансового расчета"""
    kpi: FinanceKPI
    cashflow: List[CashflowRow]
    warnings: Optional[List[str]] = None


class OptimizeRequest(BaseModel):
    """Запрос оптимизации"""
    project: Dict[str, Any]  # ProjectInput как dict для гибкости
    targets: Dict[str, float]
    weights: Dict[str, float]


class OptimizeResult(BaseModel):
    """Результат оптимизации"""
    kpiBefore: FinanceKPI
    kpiAfter: FinanceKPI
    structureBefore: List[StructureBlock]
    structureAfter: List[StructureBlock]
    trajectory: List[Dict[str, Any]]  # История оптимизации


class AreasResult(BaseModel):
    """Результаты расчета площадей"""
    gfa_total: float
    res_total: float
    com_total: float
    soc_total: float
    res_sell: float
    com_sell: float


class ApiResponse(BaseModel):
    """Полный ответ API (legacy совместимость)"""
    periodicity: str = "quarter"
    horizon_periods: int
    areas: AreasResult
    streams: Dict[str, List[float]]
    kpi: FinanceKPI
    site_index: Optional[float] = None
    deficits: Optional[Dict[str, float]] = None
    recommendations: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    infrastructure_warnings: Optional[List[str]] = None
    site_warnings: Optional[List[str]] = None
