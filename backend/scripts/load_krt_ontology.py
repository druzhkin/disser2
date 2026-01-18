"""
Скрипт загрузки онтологии КРТ в Neo4j.

Загружает иерархическую структуру критериев оценки
инвестиционной привлекательности участков.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

from neo4j import GraphDatabase

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


class KRTOntologyLoader:
    """Загрузчик онтологии КРТ в Neo4j."""

    def __init__(self, uri: str, user: str, password: str) -> None:
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self) -> None:
        """Закрыть соединение с Neo4j."""
        self.driver.close()

    def clear_ontology(self) -> None:
        """Удалить существующую онтологию."""
        with self.driver.session() as session:
            session.run("MATCH (n:OntologyNode) DETACH DELETE n")
            log.info("Existing ontology cleared")

    def _create_node(
        self, tx: Any, node_data: Dict[str, Any], parent_id: str | None = None
    ) -> None:
        """Создать узел онтологии в Neo4j."""
        query = """
        CREATE (n:OntologyNode {
            id: $id,
            name: $name,
            weight: $weight,
            type: $type
        })
        """
        tx.run(
            query,
            id=node_data["id"],
            name=node_data["name"],
            weight=node_data["weight"],
            type=node_data["type"],
        )

        # Связь с родителем
        if parent_id:
            relation_query = """
            MATCH (parent:OntologyNode {id: $parent_id})
            MATCH (child:OntologyNode {id: $child_id})
            CREATE (parent)-[:HAS_CHILD {weight: $weight}]->(child)
            """
            tx.run(
                relation_query,
                parent_id=parent_id,
                child_id=node_data["id"],
                weight=node_data["weight"],
            )

    def _load_node_recursive(
        self, tx: Any, node: Dict[str, Any], parent_id: str | None = None
    ) -> None:
        """Рекурсивно загрузить узел и его детей."""
        self._create_node(tx, node, parent_id)

        # Загрузить детей
        if "children" in node:
            for child in node["children"]:
                self._load_node_recursive(tx, child, node["id"])

    def load_ontology(self, ontology_path: str) -> None:
        """
        Загрузить онтологию из JSON файла.

        Args:
            ontology_path: Путь к JSON файлу с онтологией
        """
        # Читать JSON
        with open(ontology_path, "r", encoding="utf-8") as f:
            ontology = json.load(f)

        log.info(f"Loading ontology version {ontology['ontology_version']}")

        # Очистить существующую онтологию
        self.clear_ontology()

        # Загрузить корневой узел
        with self.driver.session() as session:
            root = ontology["root"]
            session.execute_write(self._load_node_recursive, root)

        log.info("Ontology loaded successfully")

    def verify_ontology(self) -> Dict[str, Any]:
        """
        Проверить загруженную онтологию.

        Returns:
            Статистика онтологии
        """
        with self.driver.session() as session:
            # Количество узлов
            result = session.run("MATCH (n:OntologyNode) RETURN count(n) as count")
            node_count = result.single()["count"]

            # Количество связей
            result = session.run("MATCH ()-[r:HAS_CHILD]->() RETURN count(r) as count")
            relation_count = result.single()["count"]

            # Типы узлов
            result = session.run(
                """
                MATCH (n:OntologyNode)
                RETURN n.type as type, count(n) as count
                ORDER BY count DESC
                """
            )
            type_counts = {record["type"]: record["count"] for record in result}

            # Максимальная глубина
            result = session.run(
                """
                MATCH path = (root:OntologyNode {type: 'root'})-[:HAS_CHILD*]->(leaf)
                WHERE NOT (leaf)-[:HAS_CHILD]->()
                RETURN length(path) as depth
                ORDER BY depth DESC
                LIMIT 1
                """
            )
            max_depth = result.single()["depth"] if result.peek() else 0

            stats = {
                "node_count": node_count,
                "relation_count": relation_count,
                "type_counts": type_counts,
                "max_depth": max_depth,
            }

            log.info(f"Ontology stats: {stats}")
            return stats

    def get_categories(self) -> List[Dict[str, Any]]:
        """
        Получить список категорий верхнего уровня.

        Returns:
            Список категорий
        """
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (root:OntologyNode {type: 'root'})-[:HAS_CHILD]->(cat:OntologyNode)
                RETURN cat.id as id, cat.name as name, cat.weight as weight
                ORDER BY cat.weight DESC
                """
            )
            categories = [
                {"id": rec["id"], "name": rec["name"], "weight": rec["weight"]}
                for rec in result
            ]
            return categories

    def get_criteria_by_category(self, category_id: str) -> List[Dict[str, Any]]:
        """
        Получить критерии для категории.

        Args:
            category_id: ID категории

        Returns:
            Список критериев
        """
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (cat:OntologyNode {id: $category_id})-[:HAS_CHILD*]->(crit)
                RETURN crit.id as id, crit.name as name,
                       crit.weight as weight, crit.type as type
                ORDER BY crit.weight DESC
                """,
                category_id=category_id,
            )
            criteria = [
                {
                    "id": rec["id"],
                    "name": rec["name"],
                    "weight": rec["weight"],
                    "type": rec["type"],
                }
                for rec in result
            ]
            return criteria


def main() -> None:
    """Основная функция загрузки."""
    # Путь к файлу онтологии
    ontology_path = Path(__file__).parent.parent / "ontology" / "krt_ontology.json"

    # Настройки Neo4j (из переменных окружения или по умолчанию)
    import os

    NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

    # Создать загрузчик
    loader = KRTOntologyLoader(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)

    try:
        # Загрузить онтологию
        log.info(f"Loading ontology from {ontology_path}")
        loader.load_ontology(str(ontology_path))

        # Проверить
        stats = loader.verify_ontology()
        log.info(f"Ontology verification: {stats}")

        # Показать категории
        categories = loader.get_categories()
        log.info(f"Top-level categories ({len(categories)}):")
        for cat in categories:
            log.info(f"  - {cat['name']} (weight: {cat['weight']})")

    finally:
        loader.close()


if __name__ == "__main__":
    main()

