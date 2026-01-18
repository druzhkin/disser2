from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class OwnershipType(str, Enum):
    """Тип владения участком"""
    OWNERSHIP = "собственность"
    LEASE = "аренда"


class SalesPhase(str, Enum):
    """Фаза начала продаж"""
    BEFORE_RC = "до_РС"
    AFTER_RC = "после_РС"


class StructureCode(str, Enum):
    """Коды типов застройки"""
    RESIDENTIAL = "ЖИЛЬЕ"
    COMMERCIAL = "КОММЕРЦИЯ"
    SOCIAL = "СОЦОБЪЕКТЫ"
    APARTMENTS = "АППАРТАМЕНТЫ"
    PARKING = "МАШИНОМЕСТА"


class SitePassport(BaseModel):
    """Паспорт участка"""
    name: str
    address: str = ""
    cadNumber: str
    ownership: OwnershipType
    areaGa: float = Field(..., gt=0)
    densityM2PerHa: float = Field(..., gt=0)
    maxFloors: Optional[int] = Field(None, gt=0)
    lat: Optional[float] = None
    lng: Optional[float] = None


class StructureBlock(BaseModel):
    """Блок застройки"""
    code: StructureCode
    areaM2: Optional[float] = Field(None, ge=0)
    qtyUnits: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = ""

    class Config:
        use_enum_values = True


class PricesConfig(BaseModel):
    """Конфигурация цен"""
    resiPrice: float = Field(..., gt=0)
    aptsPrice: float = Field(..., ge=0)
    commPriceShell: float = Field(..., gt=0)
    commPriceFinish: Optional[float] = Field(None, ge=0)
    parkingPricePerUnit: Optional[float] = Field(None, ge=0)
    discountResi: Optional[float] = Field(None, ge=0, le=100)
    discountApts: Optional[float] = Field(None, ge=0, le=100)
    discountComm: Optional[float] = Field(None, ge=0, le=100)


class CostsConfig(BaseModel):
    """Конфигурация затрат"""
    designPctOfCapex: Optional[float] = Field(None, ge=0, le=100)
    techConnectRub: Optional[float] = Field(None, ge=0)
    smpHousingRubM2: Optional[float] = Field(None, ge=0)
    smpCommRubM2: Optional[float] = Field(None, ge=0)
    opexAnnualRub: Optional[float] = Field(None, ge=0)


class CalendarConfig(BaseModel):
    """Календарный план"""
    preDevQuarters: int = Field(..., ge=0)
    designQuarters: int = Field(..., ge=0)
    constructionQuarters: int = Field(..., ge=0)
    landscapingQuarters: int = Field(..., ge=0)
    salesStartPhase: Optional[SalesPhase] = SalesPhase.AFTER_RC
    salesPaceDuringConstructionPct: Optional[float] = Field(None, ge=0, le=100)
    salesPaceAfterCommissionPct: Optional[float] = Field(None, ge=0, le=100)


class FinanceConfig(BaseModel):
    """Финансовые настройки"""
    vatPct: float = Field(..., ge=0, le=100)
    propertyTaxPct: float = Field(..., ge=0, le=100)
    incomeTaxPct: float = Field(..., ge=0, le=100)
    discountRateAnnual: float = Field(..., gt=0, le=1)


class AHPWeights(BaseModel):
    """Веса критериев МАИ"""
    accessibility: float = Field(..., ge=0, le=1)
    ecology: float = Field(..., ge=0, le=1)
    transport: float = Field(..., ge=0, le=1)
    socialInfra: float = Field(..., ge=0, le=1)
    economics: float = Field(..., ge=0, le=1)


class ProjectInput(BaseModel):
    """Входные данные проекта"""
    site: SitePassport
    structure: List[StructureBlock] = Field(..., min_items=1)
    prices: PricesConfig
    costs: CostsConfig
    calendar: CalendarConfig
    finance: FinanceConfig
    ahp: Optional[AHPWeights] = None


class SavedProject(BaseModel):
    """Сохраненный проект"""
    id: str
    name: str
    date: str
    irr: float
    npv: float
    data: ProjectInput
