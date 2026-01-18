"""Тесты API эндпоинтов карт и онтологии."""

import pytest
from fastapi.testclient import TestClient
from main import app

# Создаем тестовый клиент
client = TestClient(app)


class TestMapAPI:
    """Тесты API карт."""

    def test_nearby_endpoint_status(self):
        """Тест статуса ответа /api/map/nearby."""
        response = client.get("/api/map/nearby", params={"lat": 55.7558, "lon": 37.6173, "radius_m": 1500})

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

    def test_nearby_endpoint_json_structure(self):
        """Тест структуры JSON ответа /api/map/nearby."""
        response = client.get("/api/map/nearby", params={"lat": 55.7558, "lon": 37.6173, "radius_m": 1500})

        assert response.status_code == 200
        data = response.json()

        # Проверяем наличие ключа objects
        assert "objects" in data, "Ответ должен содержать ключ 'objects'"

        # Проверяем что objects - это список
        assert isinstance(data["objects"], list), "'objects' должен быть списком"

        # Если есть объекты, проверяем их структуру
        if data["objects"]:
            obj = data["objects"][0]
            required_keys = ["id", "type", "name", "lat", "lon", "distance_m"]
            for key in required_keys:
                assert key in obj, f"Объект должен содержать ключ '{key}'"

            # Проверяем типы данных
            assert isinstance(obj["id"], str), "id должен быть строкой"
            assert isinstance(obj["type"], str), "type должен быть строкой"
            assert isinstance(obj["name"], str), "name должен быть строкой"
            assert isinstance(obj["lat"], (int, float)), "lat должен быть числом"
            assert isinstance(obj["lon"], (int, float)), "lon должен быть числом"
            assert isinstance(obj["distance_m"], (int, float)), "distance_m должен быть числом"

    def test_nearby_endpoint_with_different_coords(self):
        """Тест эндпоинта с разными координатами."""
        test_coords = [
            (55.7558, 37.6173),  # Москва, центр
            (59.9343, 30.3351),  # СПб
            (54.7074, 20.5073),  # Калининград
        ]

        for lat, lon in test_coords:
            response = client.get("/api/map/nearby", params={"lat": lat, "lon": lon, "radius_m": 2000})
            assert response.status_code == 200, f"Ошибка для координат ({lat}, {lon})"

            data = response.json()
            assert "objects" in data
            assert isinstance(data["objects"], list)

    def test_cadastral_endpoint_status(self):
        """Тест статуса ответа /api/map/cadastral."""
        response = client.get("/api/map/cadastral", params={"cad": "77:04:0003006:5823"})

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

    def test_cadastral_endpoint_json_structure(self):
        """Тест структуры JSON ответа /api/map/cadastral."""
        response = client.get("/api/map/cadastral", params={"cad": "77:04:0003006:5823"})

        assert response.status_code == 200
        data = response.json()

        # Проверяем наличие обязательных ключей
        required_keys = ["polygonGeoJSON", "centroid", "area_ha"]
        for key in required_keys:
            assert key in data, f"Ответ должен содержать ключ '{key}'"

        # Проверяем структуру centroid
        centroid = data["centroid"]
        assert "lat" in centroid and "lon" in centroid, "centroid должен содержать lat и lon"
        assert isinstance(centroid["lat"], (int, float)), "centroid.lat должен быть числом"
        assert isinstance(centroid["lon"], (int, float)), "centroid.lon должен быть числом"

        # Проверяем area_ha
        assert isinstance(data["area_ha"], (int, float)), "area_ha должен быть числом"
        assert data["area_ha"] > 0, "area_ha должен быть положительным"


class TestOntologyAPI:
    """Тесты API онтологии."""

    def test_ontology_all_endpoint_status(self):
        """Тест статуса ответа /api/ontology/all."""
        response = client.get("/api/ontology/all")

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

    def test_ontology_all_endpoint_json_structure(self):
        """Тест структуры JSON ответа /api/ontology/all."""
        response = client.get("/api/ontology/all")

        assert response.status_code == 200
        data = response.json()

        # Проверяем наличие обязательных ключей
        required_keys = ["nodes", "edges"]
        for key in required_keys:
            assert key in data, f"Ответ должен содержать ключ '{key}'"

        # Проверяем что nodes и edges - списки
        assert isinstance(data["nodes"], list), "'nodes' должен быть списком"
        assert isinstance(data["edges"], list), "'edges' должен быть списком"

        # Если есть узлы, проверяем их структуру
        if data["nodes"]:
            node = data["nodes"][0]
            required_node_keys = ["id", "label", "type", "attributes", "relations"]
            for key in required_node_keys:
                assert key in node, f"Узел должен содержать ключ '{key}'"

        # Если есть связи, проверяем их структуру
        if data["edges"]:
            edge = data["edges"][0]
            required_edge_keys = ["from", "to", "label"]
            for key in required_edge_keys:
                assert key in edge, f"Связь должна содержать ключ '{key}'"

    def test_ontology_add_node_endpoint(self):
        """Тест добавления узла /api/ontology/add."""
        new_node = {
            "id": "test_node_123",
            "label": "Тестовый узел",
            "type": "Участок",
            "attributes": {"площадь": 5.0},
            "relations": []
        }

        response = client.post("/api/ontology/add", json=new_node)

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

        data = response.json()
        assert "message" in data, "Ответ должен содержать сообщение"
        assert "node" in data, "Ответ должен содержать добавленный узел"

    def test_ontology_add_link_endpoint(self):
        """Тест добавления связи /api/ontology/link."""
        # Сначала добавим два узла
        node1 = {
            "id": "test_node_1",
            "label": "Узел 1",
            "type": "Участок",
            "attributes": {},
            "relations": []
        }
        node2 = {
            "id": "test_node_2",
            "label": "Узел 2",
            "type": "Инфраструктура",
            "attributes": {},
            "relations": []
        }

        client.post("/api/ontology/add", json=node1)
        client.post("/api/ontology/add", json=node2)

        # Теперь добавим связь
        link_data = {
            "from_id": "test_node_1",
            "to_id": "test_node_2",
            "label": "связан с"
        }

        response = client.post("/api/ontology/link", json=link_data)

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

        data = response.json()
        assert "message" in data, "Ответ должен содержать сообщение"

    def test_ontology_initial_data(self):
        """Тест наличия начальных данных в онтологии."""
        response = client.get("/api/ontology/all")

        assert response.status_code == 200
        data = response.json()

        # Должны быть предустановленные данные
        assert len(data["nodes"]) >= 3, "Должно быть минимум 3 узла по умолчанию"
        assert len(data["edges"]) >= 1, "Должна быть минимум 1 связь по умолчанию"


class TestOptimizerAPI:
    """Тесты API оптимизатора инфраструктуры."""

    def test_optimizer_infrastructure_endpoint_status(self):
        """Тест статуса ответа /api/optimizer/infrastructure."""
        payload = {
            "base_areas": {"school": 10000, "kindergarten": 5000},
            "ranks": {"school": 1, "kindergarten": 2},
            "weights": {"school": 0.6, "kindergarten": 0.4},
            "irr_floor": 0.12
        }

        response = client.post("/api/optimizer/infrastructure", json=payload)

        assert response.status_code == 200, f"Ожидался статус 200, получен {response.status_code}"

    def test_optimizer_infrastructure_json_structure(self):
        """Тест структуры JSON ответа /api/optimizer/infrastructure."""
        payload = {
            "base_areas": {"school": 10000, "clinic": 5000},
            "ranks": {"school": 1, "clinic": 2},
            "weights": {"school": 0.5, "clinic": 0.5},
            "irr_floor": 0.12
        }

        response = client.post("/api/optimizer/infrastructure", json=payload)

        assert response.status_code == 200
        data = response.json()

        # Проверяем наличие обязательных ключей
        required_keys = ["areas_new", "irr", "npv", "n", "f_soc"]
        for key in required_keys:
            assert key in data, f"Ответ должен содержать ключ '{key}'"

        # Проверяем типы данных
        assert isinstance(data["areas_new"], dict), "areas_new должен быть словарем"
        assert isinstance(data["irr"], (int, float)), "irr должен быть числом"
        assert isinstance(data["npv"], (int, float)), "npv должен быть числом"
        assert isinstance(data["n"], int), "n должен быть целым числом"
        assert isinstance(data["f_soc"], (int, float)), "f_soc должен быть числом"
