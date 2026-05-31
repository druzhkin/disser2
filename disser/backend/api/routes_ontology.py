"""API routes for KRT ontology."""
from fastapi import APIRouter, HTTPException, status, UploadFile, File
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import logging

from backend.modules.ontology import KRTOntology, OntologyRepository
from backend.modules.ontology.weights_library import WeightsLibrary
from backend.modules.ontology.weights_matcher import WeightsMatcher
from backend.modules.social.ahp_weights import AHPWeightsCalculator

log = logging.getLogger("ontology_api")

router = APIRouter(tags=["ontology"])

# Global ontology instance
_ontology: Optional[KRTOntology] = None
_repository: Optional[OntologyRepository] = None


def get_ontology() -> KRTOntology:
    """Get or create global ontology instance."""
    global _ontology
    if _ontology is None:
        _ontology = KRTOntology()
        _ontology.build_criteria_hierarchy()
    return _ontology


def get_repository() -> OntologyRepository:
    """Get or create global repository instance."""
    global _repository
    if _repository is None:
        _repository = OntologyRepository()
    return _repository


# ============ Pydantic Models ============


class CriterionCreate(BaseModel):
    """Model for creating a criterion."""
    id: str
    name: str
    weight: float
    parent_id: Optional[str] = None


class PlotCreate(BaseModel):
    """Model for creating a land plot."""
    id: str
    name: str
    area_ga: float
    coordinates: Optional[Dict[str, float]] = None
    properties: Optional[Dict[str, Any]] = None


class PlotEvaluation(BaseModel):
    """Model for plot evaluation."""
    plot_id: str
    criterion_id: str
    score: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    neo4j_available: bool
    message: str


class InitializeResponse(BaseModel):
    """Initialize response."""
    status: str
    nodes_created: int
    message: str


class CriteriaResponse(BaseModel):
    """Criteria hierarchy response."""
    criteria: List[Dict[str, Any]]


class WeightsResponse(BaseModel):
    """Weights response."""
    weights: Dict[str, float]


class PlotInfrastructureRequest(BaseModel):
    """Request for calculating weights for a plot."""
    infrastructure_distances: Dict[str, int]
    walking_speed: int = 80  # м/мин


class WeightsLibraryResponse(BaseModel):
    """Response for weights library upload."""
    status: str
    weights_count: int
    message: str


# ============ Endpoints ============


@router.get("/ontology/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check Neo4j connection health."""
    repo = get_repository()
    neo4j_available = repo.is_available()

    return HealthResponse(
        status="healthy" if neo4j_available else "degraded",
        neo4j_available=neo4j_available,
        message="Neo4j is available" if neo4j_available else "Neo4j is unavailable, using fallback mode",
    )


@router.post("/ontology/initialize", response_model=InitializeResponse)
async def initialize_ontology() -> InitializeResponse:
    """Initialize ontology in Neo4j."""
    try:
        ontology = get_ontology()
        repo = get_repository()

        if repo.is_available():
            nodes_created = repo.save_ontology(ontology)
            return InitializeResponse(
                status="success",
                nodes_created=nodes_created,
                message=f"Ontology initialized with {nodes_created} nodes",
            )
        else:
            # Return info about in-memory ontology
            return InitializeResponse(
                status="success_memory",
                nodes_created=len(ontology.get_all_nodes()),
                message="Ontology initialized in memory (Neo4j unavailable)",
            )

    except Exception as e:
        log.error(f"Error initializing ontology: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/ontology/criteria", response_model=CriteriaResponse)
async def get_criteria_hierarchy() -> CriteriaResponse:
    """Get criteria hierarchy."""
    try:
        repo = get_repository()

        if repo.is_available():
            criteria = repo.load_criteria_hierarchy()
            if criteria:
                return CriteriaResponse(criteria=criteria)

        # Fallback to in-memory ontology
        ontology = get_ontology()
        root = ontology.get_node_by_id("investment_attractiveness")
        if root:
            criteria = [_build_hierarchy_response(ontology, root)]
            return CriteriaResponse(criteria=criteria)

        return CriteriaResponse(criteria=[])

    except Exception as e:
        log.error(f"Error getting criteria: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


def _build_hierarchy_response(ontology: KRTOntology, node_id: str) -> Dict[str, Any]:
    """Build hierarchy response recursively."""
    if isinstance(node_id, str):
        node = ontology.get_node_by_id(node_id)
    else:
        node = node_id

    children_nodes = ontology.get_children(node.id)
    children = [_build_hierarchy_response(ontology, child.id) for child in children_nodes]

    return {
        "id": node.id,
        "name": node.name,
        "weight": node.weight,
        "children": children,
    }


@router.get("/ontology/weights", response_model=WeightsResponse)
async def get_weights() -> WeightsResponse:
    """Get criteria weights."""
    try:
        repo = get_repository()
        weights = repo.get_criteria_weights()

        if not weights:
            # Fallback to in-memory ontology
            ontology = get_ontology()
            weights = {node.id: node.weight for node in ontology.get_all_nodes()}

        return WeightsResponse(weights=weights)

    except Exception as e:
        log.error(f"Error getting weights: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/ontology/plots")
async def add_plot(plot: PlotCreate) -> Dict[str, str]:
    """Add a land plot to ontology."""
    try:
        repo = get_repository()
        success = repo.add_land_plot(
            plot_id=plot.id,
            name=plot.name,
            area_ga=plot.area_ga,
            properties=plot.properties or {},
        )

        if success or not repo.is_available():
            return {
                "status": "success",
                "plot_id": plot.id,
                "message": f"Plot {plot.id} added successfully",
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add plot",
            )

    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error adding plot: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/ontology/evaluate")
async def evaluate_plot(evaluation: PlotEvaluation) -> Dict[str, str]:
    """Evaluate a plot against a criterion."""
    try:
        repo = get_repository()
        success = repo.evaluate_plot_against_criterion(
            plot_id=evaluation.plot_id,
            criterion_id=evaluation.criterion_id,
            score=evaluation.score,
        )

        if success or not repo.is_available():
            return {
                "status": "success",
                "plot_id": evaluation.plot_id,
                "criterion_id": evaluation.criterion_id,
                "score": evaluation.score,
                "message": "Plot evaluation recorded",
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to record evaluation",
            )

    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error evaluating plot: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/ontology/plots/{plot_id}/evaluations")
async def get_plot_evaluations(plot_id: str) -> Dict[str, Any]:
    """Get all evaluations for a plot."""
    try:
        repo = get_repository()
        evaluations = repo.get_plot_evaluations(plot_id)

        return {
            "plot_id": plot_id,
            "evaluations": evaluations,
        }

    except Exception as e:
        log.error(f"Error getting plot evaluations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/ontology/weights/load-from-excel", response_model=WeightsLibraryResponse)
async def load_weights_from_excel(file: UploadFile = File(...)) -> WeightsLibraryResponse:
    """
    Загрузить библиотеку весов из Excel файла в Neo4j.
    
    Ожидаемый формат Excel файла:
    - Колонка A: категория (расположение, окружение, пзз, и т.д.)
    - Колонка B: подкатегория (внутри_мкад, позитивное, и т.д.)
    - Колонка C: критерий (до_5_мин_пешей, образование, и т.д.)
    - Колонка D: вес (float)
    """
    try:
        repo = get_repository()
        weights_library = WeightsLibrary(repository=repo)
        
        # Читаем файл
        contents = await file.read()
        
        # Загружаем из Excel
        weights_structure = weights_library.load_from_excel(contents)
        
        # Сохраняем в Neo4j
        if repo.is_available():
            weights_count = weights_library.save_to_neo4j(weights_structure)
            return WeightsLibraryResponse(
                status="success",
                weights_count=weights_count,
                message=f"Loaded {weights_count} weights from Excel into Neo4j"
            )
        else:
            weights_count = weights_library.count_weights(weights_structure)
            return WeightsLibraryResponse(
                status="success_memory",
                weights_count=weights_count,
                message=f"Loaded {weights_count} weights from Excel (Neo4j unavailable)"
            )
            
    except Exception as e:
        log.error(f"Error loading weights from Excel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/ontology/weights/calculate", response_model=WeightsResponse)
async def calculate_weights_for_plot(request: PlotInfrastructureRequest) -> WeightsResponse:
    """
    Рассчитать МАИ веса для участка на основе расстояний до инфраструктуры.
    
    Args:
        request: Расстояния до объектов инфраструктуры (в метрах) и скорость ходьбы
        
    Returns:
        Веса критериев для расчета F_соц
        
    Пример:
        {
            "infrastructure_distances": {
                "school_distance_m": 500,
                "clinic_distance_m": 800,
                "sport_distance_m": 1200,
                "retail_distance_m": 400,
                "office_distance_m": 1200
            },
            "walking_speed": 80
        }
    """
    try:
        repo = get_repository()
        calculator = AHPWeightsCalculator(use_neo4j=repo.is_available())
        
        # Рассчитываем веса с использованием библиотеки
        weights = calculator.calculate_weights(
            plot_infrastructure=request.infrastructure_distances,
            use_library=repo.is_available()
        )
        
        return WeightsResponse(weights=weights)
        
    except Exception as e:
        log.error(f"Error calculating weights: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
