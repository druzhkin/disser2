"""Neo4j configuration and connection management."""
from neo4j import GraphDatabase
from typing import Optional
import os
import logging

log = logging.getLogger("neo4j_config")


class Neo4jConnection:
    """Singleton connection manager for Neo4j."""

    _instance: Optional["Neo4jConnection"] = None
    _driver = None

    def __new__(cls) -> "Neo4jConnection":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if self._driver is None:
            uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            user = os.getenv("NEO4J_USER", "neo4j")
            password = os.getenv("NEO4J_PASSWORD", "password")
            try:
                self._driver = GraphDatabase.driver(uri, auth=(user, password))
                log.info(f"Neo4j connection initialized: {uri}")
            except Exception as e:
                log.warning(f"Failed to initialize Neo4j: {e}")
                self._driver = None

    @property
    def driver(self):
        return self._driver

    def close(self) -> None:
        """Close Neo4j driver connection."""
        if self._driver:
            self._driver.close()
            log.info("Neo4j connection closed")

    def verify_connectivity(self) -> bool:
        """Check if Neo4j is available."""
        try:
            if self._driver is None:
                return False
            self._driver.verify_connectivity()
            return True
        except Exception as e:
            log.debug(f"Neo4j connectivity check failed: {e}")
            return False

    def is_available(self) -> bool:
        """Alias for verify_connectivity."""
        return self.verify_connectivity()

