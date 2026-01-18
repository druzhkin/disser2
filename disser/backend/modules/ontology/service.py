from typing import List, Dict, Any
import json
import os
from backend.models.ontology import OntologyGraph, OntologyNode, OntologyEdge, OntologyAnalysisResult, DeficitDetail


class OntologyService:
    """Сервис для работы с онтологией инфраструктуры"""

    def __init__(self):
        self.graph = self._load_default_graph()

    def _load_default_graph(self) -> OntologyGraph:
        """Загружает граф онтологии по умолчанию"""
        # Создаем простой граф инфраструктуры
        nodes = [
            OntologyNode(id="school", label="Школа", group="education"),
            OntologyNode(id="kindergarten", label="Детский сад", group="education"),
            OntologyNode(id="hospital", label="Больница", group="healthcare"),
            OntologyNode(id="clinic", label="Поликлиника", group="healthcare"),
            OntologyNode(id="park", label="Парк", group="recreation"),
            OntologyNode(id="sport", label="Спортивный комплекс", group="recreation"),
            OntologyNode(id="shop", label="Магазин", group="commerce"),
            OntologyNode(id="mall", label="Торговый центр", group="commerce"),
            OntologyNode(id="bus_stop", label="Остановка", group="transport"),
            OntologyNode(id="metro", label="Метро", group="transport"),
        ]

        edges = [
            OntologyEdge(from_node="school", to_node="kindergarten", weight=0.8, relation_type="related"),
            OntologyEdge(from_node="hospital", to_node="clinic", weight=0.9, relation_type="related"),
            OntologyEdge(from_node="park", to_node="sport", weight=0.7, relation_type="related"),
            OntologyEdge(from_node="shop", to_node="mall", weight=0.8, relation_type="related"),
            OntologyEdge(from_node="bus_stop", to_node="metro", weight=0.6, relation_type="connected"),
        ]

        return OntologyGraph(nodes=nodes, edges=edges)

    def get_graph(self) -> OntologyGraph:
        """Возвращает граф онтологии"""
        return self.graph

    def analyze_infrastructure(self, latitude: float, longitude: float,
                             radius_km: float = 2.0, project_area: float = 0) -> OntologyAnalysisResult:
        """
        Анализирует инфраструктурную обеспеченность участка

        Args:
            latitude: Широта участка
            longitude: Долгота участка
            radius_km: Радиус поиска
            project_area: Площадь участка (га)

        Returns:
            Результат анализа
        """
        # Моковые данные инфраструктуры (в реальном проекте здесь был бы запрос к API карт)
        mock_infrastructure = [
            {"type": "school", "lat": latitude + 0.01, "lng": longitude + 0.01, "distance": 450, "coverage": 0.8},
            {"type": "kindergarten", "lat": latitude - 0.005, "lng": longitude + 0.008, "distance": 320, "coverage": 0.9},
            {"type": "clinic", "lat": latitude + 0.008, "lng": longitude - 0.005, "distance": 680, "coverage": 0.4},
            {"type": "park", "lat": latitude - 0.003, "lng": longitude - 0.002, "distance": 250, "coverage": 0.7},
            {"type": "sport", "lat": latitude + 0.012, "lng": longitude + 0.003, "distance": 1200, "coverage": 0.3},
            {"type": "shop", "lat": latitude + 0.002, "lng": longitude - 0.008, "distance": 350, "coverage": 0.8},
            {"type": "mall", "lat": latitude - 0.015, "lng": longitude + 0.005, "distance": 850, "coverage": 0.6},
            {"type": "bus_stop", "lat": latitude + 0.001, "lng": longitude + 0.003, "distance": 150, "coverage": 0.9},
        ]

        # Преобразуем в детали дефицита
        details = []
        total_deficit = 0

        type_labels = {
            "school": "Школа",
            "kindergarten": "Детский сад",
            "clinic": "Поликлиника",
            "park": "Парк",
            "sport": "Спортивный комплекс",
            "shop": "Магазин",
            "mall": "Торговый центр",
            "bus_stop": "Остановка общественного транспорта",
        }

        for infra in mock_infrastructure:
            infra_type = infra["type"]
            distance = infra["distance"]
            coverage = infra["coverage"]

            # Определяем вердикт
            verdict = "ок" if coverage >= 0.6 else "дефицит"
            if verdict == "дефицит":
                total_deficit += (1 - coverage)

            details.append(DeficitDetail(
                type=type_labels.get(infra_type, infra_type),
                distance=distance,
                coveragePct=coverage * 100,
                verdict=verdict
            ))

        # Вычисляем интегральный индекс дефицита
        deficit_index = min(total_deficit / len(mock_infrastructure), 1.0)

        # Создаем инфраструктурные объекты
        infrastructure_objects = [
            {
                "id": f"{infra['type']}_{i}",
                "name": type_labels.get(infra["type"], infra["type"]),
                "type": infra["type"],
                "latitude": infra["lat"],
                "longitude": infra["lng"],
                "distance": infra["distance"],
                "coverage": infra["coverage"],
                "description": f"Расстояние: {infra['distance']}м, обеспеченность: {infra['coverage']*100:.1f}%"
            }
            for i, infra in enumerate(mock_infrastructure)
        ]

        return OntologyAnalysisResult(
            deficitIndex=deficit_index,
            details=details,
            infrastructure=infrastructure_objects,
            recommendations=[
                "Рекомендуется развитие социальной инфраструктуры",
                "Увеличить количество спортивных объектов",
                "Оптимизировать транспортную доступность"
            ] if deficit_index > 0.5 else []
        )


# Глобальный экземпляр сервиса
ontology_service = OntologyService()
