"""KRT ontology model for real estate development projects."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class NodeType(str, Enum):
    """Types of ontology nodes."""
    CRITERION = "criterion"
    ALTERNATIVE = "alternative"
    LAND_PLOT = "land_plot"
    BUILDING = "building"
    SOCIAL_OBJECT = "social_object"
    INFRASTRUCTURE = "infrastructure"


@dataclass
class OntologyNode:
    """Represents a node in the KRT ontology."""
    id: str
    name: str
    node_type: NodeType
    properties: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None
    weight: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "node_type": self.node_type.value,
            "properties": self.properties,
            "parent_id": self.parent_id,
            "weight": self.weight,
        }


@dataclass
class OntologyRelation:
    """Represents a relation between ontology nodes."""
    source_id: str
    target_id: str
    relation_type: str
    weight: float = 1.0
    properties: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert relation to dictionary."""
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "relation_type": self.relation_type,
            "weight": self.weight,
            "properties": self.properties,
        }


# Default criteria hierarchy for AHP
DEFAULT_CRITERIA: Dict[str, Any] = {
    "investment_attractiveness": {
        "id": "investment_attractiveness",
        "name": "Инвестиционная привлекательность",
        "weight": 1.0,
        "children": [
            {
                "id": "location",
                "name": "Местоположение",
                "weight": 0.25,
                "children": [
                    {"id": "distance_mkad", "name": "Расстояние от МКАД", "weight": 0.4},
                    {"id": "distance_center", "name": "Расстояние от центра", "weight": 0.3},
                    {"id": "transport", "name": "Транспортная доступность", "weight": 0.3},
                ]
            },
            {
                "id": "infrastructure",
                "name": "Инфраструктура",
                "weight": 0.20,
                "children": [
                    {"id": "social_objects", "name": "Социальные объекты", "weight": 0.5},
                    {"id": "utilities", "name": "Инженерные сети", "weight": 0.5},
                ]
            },
            {
                "id": "economics",
                "name": "Экономические показатели",
                "weight": 0.30,
                "children": [
                    {"id": "land_price", "name": "Цена земли", "weight": 0.4},
                    {"id": "construction_cost", "name": "Стоимость строительства", "weight": 0.3},
                    {"id": "expected_revenue", "name": "Ожидаемая выручка", "weight": 0.3},
                ]
            },
            {
                "id": "regulations",
                "name": "Нормативные ограничения",
                "weight": 0.15,
                "children": [
                    {"id": "density_limit", "name": "Плотность застройки", "weight": 0.5},
                    {"id": "height_limit", "name": "Этажность", "weight": 0.5},
                ]
            },
            {
                "id": "environment",
                "name": "Окружение",
                "weight": 0.10,
                "children": [
                    {"id": "industrial_zones", "name": "Промзоны рядом", "weight": 0.6},
                    {"id": "green_areas", "name": "Озеленение", "weight": 0.4},
                ]
            },
        ]
    }
}


class KRTOntology:
    """KRT ontology for real estate development projects."""

    def __init__(self) -> None:
        """Initialize empty ontology."""
        self.nodes: Dict[str, OntologyNode] = {}
        self.relations: List[OntologyRelation] = []

    def add_node(self, node: OntologyNode) -> None:
        """Add a node to the ontology."""
        self.nodes[node.id] = node

    def add_relation(self, relation: OntologyRelation) -> None:
        """Add a relation to the ontology."""
        # Verify nodes exist
        if relation.source_id not in self.nodes:
            raise ValueError(f"Source node {relation.source_id} not found")
        if relation.target_id not in self.nodes:
            raise ValueError(f"Target node {relation.target_id} not found")
        self.relations.append(relation)

    def get_node_by_id(self, node_id: str) -> Optional[OntologyNode]:
        """Get node by ID."""
        return self.nodes.get(node_id)

    def get_children(self, parent_id: str) -> List[OntologyNode]:
        """Get children of a parent node."""
        children = []
        for node in self.nodes.values():
            if node.parent_id == parent_id:
                children.append(node)
        return children

    def get_relations_from(self, source_id: str) -> List[OntologyRelation]:
        """Get all relations from a source node."""
        return [r for r in self.relations if r.source_id == source_id]

    def get_relations_to(self, target_id: str) -> List[OntologyRelation]:
        """Get all relations to a target node."""
        return [r for r in self.relations if r.target_id == target_id]

    def build_criteria_hierarchy(self) -> None:
        """Build criteria hierarchy from DEFAULT_CRITERIA."""
        self._add_criteria_recursive(DEFAULT_CRITERIA["investment_attractiveness"], parent_id=None)

    def _add_criteria_recursive(self, criterion_spec: Dict[str, Any], parent_id: Optional[str]) -> None:
        """Recursively add criteria from specification."""
        node = OntologyNode(
            id=criterion_spec["id"],
            name=criterion_spec["name"],
            node_type=NodeType.CRITERION,
            weight=criterion_spec.get("weight", 1.0),
            parent_id=parent_id,
        )
        self.add_node(node)

        if parent_id:
            # Create relation from parent to child
            relation = OntologyRelation(
                source_id=parent_id,
                target_id=node.id,
                relation_type="HAS_CHILD",
                weight=node.weight,
            )
            self.relations.append(relation)

        # Process children
        for child_spec in criterion_spec.get("children", []):
            self._add_criteria_recursive(child_spec, parent_id=node.id)

    def get_all_nodes(self) -> List[OntologyNode]:
        """Get all nodes in the ontology."""
        return list(self.nodes.values())

    def get_criteria_nodes(self) -> List[OntologyNode]:
        """Get all criterion nodes."""
        return [n for n in self.nodes.values() if n.node_type == NodeType.CRITERION]

    def get_leaf_criteria(self) -> List[OntologyNode]:
        """Get leaf criterion nodes (without children)."""
        leaf_criteria = []
        for node in self.get_criteria_nodes():
            children = self.get_children(node.id)
            if not children:
                leaf_criteria.append(node)
        return leaf_criteria

    def to_dict(self) -> Dict[str, Any]:
        """Convert ontology to dictionary."""
        return {
            "nodes": {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            "relations": [r.to_dict() for r in self.relations],
        }

