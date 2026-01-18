from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class OntologyNode(BaseModel):
    """Узел графа онтологии"""
    id: str
    label: str
    group: str
    properties: Optional[Dict[str, Any]] = None


class OntologyEdge(BaseModel):
    """Ребро графа онтологии"""
    from_node: str = Field(..., alias="from")
    to_node: str = Field(..., alias="to")
    weight: float = Field(..., ge=0, le=1)
    relation_type: Optional[str] = None

    class Config:
        populate_by_name = True


class OntologyGraph(BaseModel):
    """Граф онтологии"""
    nodes: List[OntologyNode]
    edges: List[OntologyEdge]
    metadata: Optional[Dict[str, Any]] = None


class InfrastructureObject(BaseModel):
    """Объект инфраструктуры"""
    id: str
    name: str
    type: str  # "school", "hospital", "park", etc.
    latitude: float
    longitude: float
    distance: float  # в метрах
    coverage: float  # обеспеченность (0-1)
    capacity: Optional[int] = None
    description: Optional[str] = None


class DeficitDetail(BaseModel):
    """Детали инфраструктурного дефицита"""
    type: str
    distance: float
    coveragePct: float
    verdict: str  # "ок" или "дефицит"
    required: Optional[int] = None
    existing: Optional[int] = None


class OntologyAnalysisRequest(BaseModel):
    """Запрос анализа онтологии"""
    latitude: float
    longitude: float
    radiusKm: Optional[float] = 2.0
    projectArea: Optional[float] = None


class OntologyAnalysisResult(BaseModel):
    """Результат анализа онтологии"""
    deficitIndex: float = Field(..., ge=0, le=1)
    details: List[DeficitDetail]
    infrastructure: List[InfrastructureObject]
    recommendations: Optional[List[str]] = None
