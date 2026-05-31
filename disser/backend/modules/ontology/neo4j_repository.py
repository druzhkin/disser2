"""Neo4j repository for KRT ontology persistence."""
from typing import Dict, List, Optional, Any
import logging
from backend.core.neo4j_config import Neo4jConnection
from .krt_ontology import KRTOntology, OntologyNode, OntologyRelation, NodeType

log = logging.getLogger("ontology_repository")


class OntologyRepository:
    """Repository for managing KRT ontology in Neo4j."""

    def __init__(self) -> None:
        """Initialize repository with Neo4j connection."""
        self.connection = Neo4jConnection()
        self.driver = self.connection.driver

    def is_available(self) -> bool:
        """Check if Neo4j is available."""
        return self.connection.is_available()

    def save_ontology(self, ontology: KRTOntology) -> int:
        """
        Save entire ontology to Neo4j.
        Returns number of nodes created.
        """
        if not self.is_available():
            log.warning("Neo4j not available, skipping save")
            return 0

        try:
            with self.driver.session() as session:
                # Clear existing data
                session.run("MATCH (n) DETACH DELETE n")

                # Create nodes
                nodes_created = 0
                for node in ontology.get_all_nodes():
                    self._create_node(session, node)
                    nodes_created += 1

                # Create relations
                for relation in ontology.relations:
                    self._create_relation(session, relation)

                log.info(f"Saved ontology: {nodes_created} nodes")
                return nodes_created

        except Exception as e:
            log.error(f"Error saving ontology: {e}")
            return 0

    def _create_node(self, session, node: OntologyNode) -> None:
        """Create a node in Neo4j."""
        query = """
        CREATE (n {
            id: $id,
            name: $name,
            node_type: $node_type,
            weight: $weight
        })
        RETURN n
        """
        session.run(
            query,
            id=node.id,
            name=node.name,
            node_type=node.node_type.value,
            weight=node.weight,
        )

    def _create_relation(self, session, relation: OntologyRelation) -> None:
        """Create a relation in Neo4j."""
        query = """
        MATCH (a {id: $source_id})
        MATCH (b {id: $target_id})
        CREATE (a)-[r:HAS_CHILD {weight: $weight}]->(b)
        """
        session.run(
            query,
            source_id=relation.source_id,
            target_id=relation.target_id,
            weight=relation.weight,
        )

    def load_criteria_hierarchy(self) -> List[Dict[str, Any]]:
        """Load criteria hierarchy from Neo4j."""
        if not self.is_available():
            log.warning("Neo4j not available, returning empty hierarchy")
            return []

        try:
            with self.driver.session() as session:
                # Get root criterion
                query = """
                MATCH (c {node_type: 'criterion'})
                WHERE NOT (c)<-[:HAS_CHILD]-()
                RETURN c.id as id, c.name as name, c.weight as weight
                LIMIT 1
                """
                result = session.run(query)
                root = result.single()

                if not root:
                    return []

                return [self._build_hierarchy_node(session, root["id"])]

        except Exception as e:
            log.error(f"Error loading criteria hierarchy: {e}")
            return []

    def _build_hierarchy_node(self, session, node_id: str) -> Dict[str, Any]:
        """Recursively build hierarchy node."""
        query = """
        MATCH (n {id: $id})
        OPTIONAL MATCH (n)-[r:HAS_CHILD]->(child)
        RETURN n.id as id, n.name as name, n.weight as weight, collect(child.id) as children
        """
        result = session.run(query, id=node_id)
        row = result.single()

        node_data = {
            "id": row["id"],
            "name": row["name"],
            "weight": row["weight"],
            "children": [],
        }

        # Recursively add children
        for child_id in row["children"]:
            if child_id:
                node_data["children"].append(self._build_hierarchy_node(session, child_id))

        return node_data

    def get_criteria_weights(self) -> Dict[str, float]:
        """Get all criteria weights from Neo4j."""
        if not self.is_available():
            log.warning("Neo4j not available, returning empty weights")
            return {}

        try:
            with self.driver.session() as session:
                query = """
                MATCH (c {node_type: 'criterion'})
                RETURN c.id as id, c.weight as weight
                """
                result = session.run(query)
                weights = {row["id"]: row["weight"] for row in result}
                return weights

        except Exception as e:
            log.error(f"Error getting criteria weights: {e}")
            return {}

    def add_land_plot(
        self, plot_id: str, name: str, area_ga: float, properties: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Add a land plot node to Neo4j."""
        if not self.is_available():
            log.warning("Neo4j not available, skipping add_land_plot")
            return False

        try:
            properties = properties or {}
            with self.driver.session() as session:
                query = """
                CREATE (p {
                    id: $id,
                    name: $name,
                    node_type: $node_type,
                    area_ga: $area_ga,
                    properties: $properties
                })
                """
                session.run(
                    query,
                    id=plot_id,
                    name=name,
                    node_type=NodeType.LAND_PLOT.value,
                    area_ga=area_ga,
                    properties=properties,
                )
                log.info(f"Added land plot: {plot_id}")
                return True

        except Exception as e:
            log.error(f"Error adding land plot: {e}")
            return False

    def evaluate_plot_against_criterion(
        self, plot_id: str, criterion_id: str, score: float
    ) -> bool:
        """Create evaluation relation between plot and criterion."""
        if not self.is_available():
            log.warning("Neo4j not available, skipping evaluate_plot_against_criterion")
            return False

        try:
            with self.driver.session() as session:
                query = """
                MATCH (p {id: $plot_id})
                MATCH (c {id: $criterion_id})
                CREATE (p)-[e:EVALUATED_BY {score: $score}]->(c)
                """
                session.run(
                    query,
                    plot_id=plot_id,
                    criterion_id=criterion_id,
                    score=score,
                )
                log.info(f"Evaluated plot {plot_id} against criterion {criterion_id}: {score}")
                return True

        except Exception as e:
            log.error(f"Error evaluating plot: {e}")
            return False

    def get_plot_evaluations(self, plot_id: str) -> Dict[str, float]:
        """Get all evaluations for a plot."""
        if not self.is_available():
            return {}

        try:
            with self.driver.session() as session:
                query = """
                MATCH (p {id: $plot_id})-[e:EVALUATED_BY]->(c)
                RETURN c.id as criterion_id, e.score as score
                """
                result = session.run(query, plot_id=plot_id)
                return {row["criterion_id"]: row["score"] for row in result}

        except Exception as e:
            log.error(f"Error getting plot evaluations: {e}")
            return {}

    def clear_database(self) -> bool:
        """Clear all data from Neo4j."""
        if not self.is_available():
            return False

        try:
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
                log.info("Neo4j database cleared")
                return True

        except Exception as e:
            log.error(f"Error clearing database: {e}")
            return False

    def save_weight_entry(
        self,
        category: str,
        subcategory: str,
        level3: str,
        accessibility: str,
        criterion: str,
        weight: float
    ) -> bool:
        """
        Сохраняет запись веса в библиотеку Neo4j.

        Args:
            category: Категория уровень 1 (location, regulations, etc.)
            subcategory: Подкатегория уровень 2 (окружение, расположение, etc.)
            level3: Уровень 3 (позитивное, негативное, etc.)
            accessibility: Доступность (до_5_мин_пешей, до_10_мин_пешей, etc.)
            criterion: Критерий (образование, медицина, etc.)
            weight: Вес (float)

        Returns:
            True если успешно сохранено
        """
        if not self.is_available():
            return False

        try:
            with self.driver.session() as session:
                query = """
                CREATE (n:WeightLibrary:Parameter {
                    category: $category,
                    subcategory: $subcategory,
                    level3: $level3,
                    accessibility: $accessibility,
                    criterion: $criterion,
                    weight: $weight
                })
                """
                session.run(
                    query,
                    category=category,
                    subcategory=subcategory,
                    level3=level3,
                    accessibility=accessibility,
                    criterion=criterion,
                    weight=weight
                )
                return True

        except Exception as e:
            log.error(f"Error saving weight entry: {e}")
            return False

    def get_weight_from_library(
        self,
        category: str,
        subcategory: str,
        accessibility: str,
        criterion: str
    ) -> Optional[float]:
        """
        Получает вес из библиотеки Neo4j.

        Args:
            category: Категория
            subcategory: Подкатегория
            accessibility: Доступность
            criterion: Критерий

        Returns:
            Вес или None если не найден
        """
        if not self.is_available():
            return None

        try:
            with self.driver.session() as session:
                query = """
                MATCH (n:WeightLibrary)
                WHERE n.category = $category
                  AND n.subcategory = $subcategory
                  AND n.accessibility = $accessibility
                  AND n.criterion = $criterion
                RETURN n.weight as weight
                LIMIT 1
                """
                result = session.run(
                    query,
                    category=category,
                    subcategory=subcategory,
                    accessibility=accessibility,
                    criterion=criterion
                )
                record = result.single()
                return record["weight"] if record else None

        except Exception as e:
            log.error(f"Error getting weight from library: {e}")
            return None

    def clear_weights_library(self) -> bool:
        """Очистить только библиотеку весов, не трогая критерии и участки."""
        if not self.is_available():
            return False

        try:
            with self.driver.session() as session:
                session.run("MATCH (n:WeightLibrary) DETACH DELETE n")
                log.info("Weights library cleared")
                return True

        except Exception as e:
            log.error(f"Error clearing weights library: {e}")
            return False

