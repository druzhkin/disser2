import os
from typing import Optional


class Config:
    """Конфигурация приложения"""

    # Flask
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    # CORS
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174").split(",")

    # Пути
    LOG_DIR: str = os.getenv("LOG_DIR", "logs")
    DATA_DIR: str = os.getenv("DATA_DIR", "data")
    UPLOAD_DIR: str = os.path.join(DATA_DIR, "uploads")
    PROJECTS_FILE: str = os.path.join(DATA_DIR, "projects.json")

    # Финансовая модель
    DEFAULT_DISCOUNT_RATE: float = float(os.getenv("DEFAULT_DISCOUNT_RATE", "0.12"))
    INFLATION_RATE: float = float(os.getenv("INFLATION_RATE", "0.04"))

    # AHP
    MAX_CONSISTENCY_RATIO: float = float(os.getenv("MAX_CONSISTENCY_RATIO", "0.1"))

    # Онтология
    DEFAULT_SEARCH_RADIUS_KM: float = float(os.getenv("DEFAULT_SEARCH_RADIUS_KM", "2.0"))

    # TEP
    TEP_STANDARDS_FILE: str = os.path.join("modules", "tep", "standards.json")

    @classmethod
    def init_dirs(cls):
        """Создает необходимые директории"""
        for dir_path in [cls.LOG_DIR, cls.DATA_DIR, cls.UPLOAD_DIR]:
            os.makedirs(dir_path, exist_ok=True)


class Neo4jConfig:
    """Конфигурация для Neo4j графовой БД"""

    ENABLED: bool = os.getenv("NEO4J_ENABLED", "false").lower() == "true"
    URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    USERNAME: str = os.getenv("NEO4J_USERNAME", "neo4j")
    PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    DATABASE: str = os.getenv("NEO4J_DATABASE", "neo4j")
    POOL_SIZE: int = int(os.getenv("NEO4J_POOL_SIZE", "50"))
    CONNECTION_TIMEOUT: float = float(os.getenv("NEO4J_TIMEOUT", "30.0"))


# Создаем необходимые директории при импорте
Config.init_dirs()
