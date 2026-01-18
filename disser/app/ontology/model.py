"""Онтологическая модель территории для КРТ.

Представляет взаимосвязи между участками, функциями застройки и инфраструктурой.
"""

from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import json


class OntologyNode(BaseModel):
    """Узел онтологии."""
    id: str
    label: str
    type: str  # e.g. 'Участок', 'Объект', 'Связь', 'Инфраструктура'
    attributes: Dict[str, Any] = {}
    relations: List[str] = []  # IDs связанных узлов

    model_config = {"arbitrary_types_allowed": True}


class OntologyGraph(BaseModel):
    """Граф онтологии."""
    nodes: List[OntologyNode] = []
    edges: List[Dict[str, str]] = []  # {"from": node_id, "to": node_id, "label": relation_type}


class OntologyStorage:
    """Хранилище онтологии в JSON файле."""

    def __init__(self, filepath: str = "app/ontology/storage.json"):
        self.filepath = filepath
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Создает файл с базовой структурой если не существует."""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Создаем базовую структуру
            initial_data = {
                "nodes": [
                    {
                        "id": "1",
                        "label": "Южный порт",
                        "type": "Участок",
                        "attributes": {"площадь": 8.4, "координаты": [55.7, 37.6]},
                        "relations": ["2", "3"]
                    },
                    {
                        "id": "2",
                        "label": "Школа №1024",
                        "type": "Инфраструктура",
                        "attributes": {"площадь": 10000, "тип": "образование"},
                        "relations": ["1"]
                    },
                    {
                        "id": "3",
                        "label": "Парк Южный",
                        "type": "Инфраструктура",
                        "attributes": {"площадь": 50000, "тип": "отдых"},
                        "relations": ["1"]
                    }
                ],
                "edges": [
                    {"from": "1", "to": "2", "label": "содержит"},
                    {"from": "1", "to": "3", "label": "содержит"}
                ]
            }
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, ensure_ascii=False, indent=2)

    def load_all(self) -> Dict:
        """Загружает всю онтологию."""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_all(self, data: Dict):
        """Сохраняет всю онтологию."""
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_node(self, node: OntologyNode):
        """Добавляет новый узел."""
        data = self.load_all()
        data["nodes"].append(node.model_dump())
        self.save_all(data)

    def update_node(self, node_id: str, updates: Dict):
        """Обновляет узел."""
        data = self.load_all()
        for node in data["nodes"]:
            if node["id"] == node_id:
                node.update(updates)
                break
        self.save_all(data)

    def delete_node(self, node_id: str):
        """Удаляет узел и связанные связи."""
        data = self.load_all()
        # Удаляем узел
        data["nodes"] = [n for n in data["nodes"] if n["id"] != node_id]
        # Удаляем связанные связи
        data["edges"] = [e for e in data["edges"]
                        if e["from"] != node_id and e["to"] != node_id]
        self.save_all(data)

    def add_edge(self, from_id: str, to_id: str, label: str):
        """Добавляет связь между узлами."""
        data = self.load_all()
        data["edges"].append({"from": from_id, "to": to_id, "label": label})
        self.save_all(data)


# Глобальный экземпляр хранилища
storage = OntologyStorage()
