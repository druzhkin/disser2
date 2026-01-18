"""Tests for KRT ontology module."""
import pytest
from backend.modules.ontology import (
    KRTOntology,
    OntologyNode,
    OntologyRelation,
    NodeType,
    OntologyRepository,
)


class TestOntologyNode:
    """Tests for OntologyNode."""

    def test_create_criterion_node(self) -> None:
        """Test creating a criterion node."""
        node = OntologyNode(
            id="location",
            name="Местоположение",
            node_type=NodeType.CRITERION,
            weight=0.25,
        )
        assert node.id == "location"
        assert node.name == "Местоположение"
        assert node.node_type == NodeType.CRITERION
        assert node.weight == 0.25

    def test_create_land_plot_node(self) -> None:
        """Test creating a land plot node."""
        node = OntologyNode(
            id="plot_001",
            name="Участок на Ленинском проспекте",
            node_type=NodeType.LAND_PLOT,
            properties={"area_ga": 5000, "coordinates": [55.7558, 37.6173]},
        )
        assert node.id == "plot_001"
        assert node.node_type == NodeType.LAND_PLOT
        assert node.properties["area_ga"] == 5000

    def test_node_to_dict(self) -> None:
        """Test converting node to dictionary."""
        node = OntologyNode(
            id="location",
            name="Местоположение",
            node_type=NodeType.CRITERION,
            weight=0.25,
        )
        node_dict = node.to_dict()
        assert node_dict["id"] == "location"
        assert node_dict["node_type"] == "criterion"


class TestOntologyRelation:
    """Tests for OntologyRelation."""

    def test_create_relation(self) -> None:
        """Test creating a relation."""
        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
            weight=0.5,
        )
        assert relation.source_id == "parent"
        assert relation.target_id == "child"
        assert relation.relation_type == "HAS_CHILD"

    def test_relation_to_dict(self) -> None:
        """Test converting relation to dictionary."""
        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
            weight=0.5,
        )
        rel_dict = relation.to_dict()
        assert rel_dict["source_id"] == "parent"
        assert rel_dict["target_id"] == "child"


class TestKRTOntology:
    """Tests for KRTOntology."""

    def test_create_empty_ontology(self) -> None:
        """Test creating an empty ontology."""
        ontology = KRTOntology()
        assert len(ontology.nodes) == 0
        assert len(ontology.relations) == 0

    def test_add_node(self) -> None:
        """Test adding a node."""
        ontology = KRTOntology()
        node = OntologyNode(
            id="location",
            name="Местоположение",
            node_type=NodeType.CRITERION,
        )
        ontology.add_node(node)
        assert "location" in ontology.nodes
        assert ontology.nodes["location"].name == "Местоположение"

    def test_add_relation(self) -> None:
        """Test adding a relation."""
        ontology = KRTOntology()
        parent = OntologyNode(
            id="parent",
            name="Parent",
            node_type=NodeType.CRITERION,
        )
        child = OntologyNode(
            id="child",
            name="Child",
            node_type=NodeType.CRITERION,
            parent_id="parent",
        )
        ontology.add_node(parent)
        ontology.add_node(child)

        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
        )
        ontology.add_relation(relation)
        assert len(ontology.relations) == 1

    def test_add_relation_nonexistent_node(self) -> None:
        """Test adding a relation with nonexistent nodes."""
        ontology = KRTOntology()
        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
        )
        with pytest.raises(ValueError):
            ontology.add_relation(relation)

    def test_get_node_by_id(self) -> None:
        """Test getting a node by ID."""
        ontology = KRTOntology()
        node = OntologyNode(
            id="location",
            name="Местоположение",
            node_type=NodeType.CRITERION,
        )
        ontology.add_node(node)
        retrieved = ontology.get_node_by_id("location")
        assert retrieved is not None
        assert retrieved.name == "Местоположение"

    def test_get_children(self) -> None:
        """Test getting children of a node."""
        ontology = KRTOntology()
        parent = OntologyNode(
            id="parent",
            name="Parent",
            node_type=NodeType.CRITERION,
        )
        child1 = OntologyNode(
            id="child1",
            name="Child 1",
            node_type=NodeType.CRITERION,
            parent_id="parent",
        )
        child2 = OntologyNode(
            id="child2",
            name="Child 2",
            node_type=NodeType.CRITERION,
            parent_id="parent",
        )
        ontology.add_node(parent)
        ontology.add_node(child1)
        ontology.add_node(child2)

        children = ontology.get_children("parent")
        assert len(children) == 2
        assert any(c.id == "child1" for c in children)
        assert any(c.id == "child2" for c in children)

    def test_build_criteria_hierarchy(self) -> None:
        """Test building criteria hierarchy from defaults."""
        ontology = KRTOntology()
        ontology.build_criteria_hierarchy()

        # Check root node exists
        root = ontology.get_node_by_id("investment_attractiveness")
        assert root is not None
        assert root.name == "Инвестиционная привлекательность"

        # Check first level children
        children = ontology.get_children("investment_attractiveness")
        assert len(children) == 5  # location, infrastructure, economics, regulations, environment

        # Check second level
        location_children = ontology.get_children("location")
        assert len(location_children) == 3  # distance_mkad, distance_center, transport

    def test_criteria_weights_sum(self) -> None:
        """Test that criteria weights sum to valid values."""
        ontology = KRTOntology()
        ontology.build_criteria_hierarchy()

        # Get first level children weights
        children = ontology.get_children("investment_attractiveness")
        weights_sum = sum(c.weight for c in children)
        assert 0.99 < weights_sum < 1.01  # Allow small rounding errors

    def test_get_leaf_criteria(self) -> None:
        """Test getting leaf criteria (no children)."""
        ontology = KRTOntology()
        ontology.build_criteria_hierarchy()

        leaf_criteria = ontology.get_leaf_criteria()
        assert len(leaf_criteria) > 0

        # Check that no leaf has children
        for leaf in leaf_criteria:
            children = ontology.get_children(leaf.id)
            assert len(children) == 0

    def test_get_all_nodes(self) -> None:
        """Test getting all nodes."""
        ontology = KRTOntology()
        ontology.build_criteria_hierarchy()

        all_nodes = ontology.get_all_nodes()
        assert len(all_nodes) > 1

    def test_get_criteria_nodes(self) -> None:
        """Test getting only criterion nodes."""
        ontology = KRTOntology()
        ontology.build_criteria_hierarchy()

        # Add a non-criterion node
        plot = OntologyNode(
            id="plot_001",
            name="Plot",
            node_type=NodeType.LAND_PLOT,
        )
        ontology.add_node(plot)

        criteria = ontology.get_criteria_nodes()
        assert all(n.node_type == NodeType.CRITERION for n in criteria)
        assert not any(n.id == "plot_001" for n in criteria)

    def test_ontology_to_dict(self) -> None:
        """Test converting ontology to dictionary."""
        ontology = KRTOntology()
        node = OntologyNode(
            id="location",
            name="Местоположение",
            node_type=NodeType.CRITERION,
        )
        ontology.add_node(node)

        ontology_dict = ontology.to_dict()
        assert "nodes" in ontology_dict
        assert "relations" in ontology_dict
        assert "location" in ontology_dict["nodes"]

    def test_get_relations_from_node(self) -> None:
        """Test getting relations from a node."""
        ontology = KRTOntology()
        parent = OntologyNode(
            id="parent",
            name="Parent",
            node_type=NodeType.CRITERION,
        )
        child = OntologyNode(
            id="child",
            name="Child",
            node_type=NodeType.CRITERION,
        )
        ontology.add_node(parent)
        ontology.add_node(child)

        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
        )
        ontology.relations.append(relation)

        relations_from = ontology.get_relations_from("parent")
        assert len(relations_from) == 1
        assert relations_from[0].target_id == "child"

    def test_get_relations_to_node(self) -> None:
        """Test getting relations to a node."""
        ontology = KRTOntology()
        parent = OntologyNode(
            id="parent",
            name="Parent",
            node_type=NodeType.CRITERION,
        )
        child = OntologyNode(
            id="child",
            name="Child",
            node_type=NodeType.CRITERION,
        )
        ontology.add_node(parent)
        ontology.add_node(child)

        relation = OntologyRelation(
            source_id="parent",
            target_id="child",
            relation_type="HAS_CHILD",
        )
        ontology.relations.append(relation)

        relations_to = ontology.get_relations_to("child")
        assert len(relations_to) == 1
        assert relations_to[0].source_id == "parent"


class TestOntologyRepository:
    """Tests for OntologyRepository (without Neo4j)."""

    def test_repository_initialization(self) -> None:
        """Test repository initialization."""
        repo = OntologyRepository()
        assert repo is not None
        # is_available() returns False if Neo4j is not running
        # This is expected behavior for test environment

    def test_repository_handles_unavailable_neo4j(self) -> None:
        """Test that repository handles Neo4j being unavailable."""
        repo = OntologyRepository()
        if not repo.is_available():
            # These should return gracefully
            assert repo.get_criteria_weights() == {}
            assert repo.load_criteria_hierarchy() == []
            assert repo.get_plot_evaluations("any_plot") == {}

