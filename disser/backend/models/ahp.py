from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class AHPCriterion(BaseModel):
    """Критерий МАИ"""
    id: str
    name: str
    weight: Optional[float] = None


class AHPComparison(BaseModel):
    """Парное сравнение критериев"""
    criterion1: str
    criterion2: str
    value: float = Field(..., gt=0)  # Значение от 1/9 до 9


class AHPWeights(BaseModel):
    """Веса критериев МАИ"""
    accessibility: float = Field(..., ge=0, le=1)
    ecology: float = Field(..., ge=0, le=1)
    transport: float = Field(..., ge=0, le=1)
    socialInfra: float = Field(..., ge=0, le=1)
    economics: float = Field(..., ge=0, le=1)


class AHPResult(BaseModel):
    """Результат анализа МАИ"""
    siteIndex: float = Field(..., ge=0, le=1)
    criteriaScores: Dict[str, float]
    consistencyRatio: Optional[float] = None
    isConsistent: bool = True
    weights: AHPWeights


class AHPRequest(BaseModel):
    """Запрос анализа МАИ"""
    method: str = "manual"  # "manual" или "csv"
    weights: Optional[AHPWeights] = None
    fileId: Optional[str] = None
    comparisons: Optional[List[AHPComparison]] = None
