from typing import List, Dict, Any


class MapService:
    """Сервис для работы с картографическими данными"""

    def find_nearby_infrastructure(self, latitude: float, longitude: float,
                                 radius_km: float = 2.0) -> List[Dict[str, Any]]:
        """
        Поиск инфраструктуры рядом с точкой

        В реальном проекте здесь был бы запрос к API карт (Yandex Maps, OSM, 2GIS)
        Пока возвращаем моковые данные
        """
        # Моковые данные инфраструктуры
        mock_data = [
            {
                "id": "school_1",
                "name": "Школа №123",
                "type": "school",
                "latitude": latitude + 0.005,
                "longitude": longitude + 0.008,
                "distance": 450,
                "address": "ул. Школьная, 15",
                "capacity": 500
            },
            {
                "id": "kindergarten_1",
                "name": "Детский сад №45",
                "type": "kindergarten",
                "latitude": latitude - 0.003,
                "longitude": longitude + 0.005,
                "distance": 320,
                "address": "ул. Детская, 8",
                "capacity": 100
            },
            {
                "id": "clinic_1",
                "name": "Поликлиника №2",
                "type": "clinic",
                "latitude": latitude + 0.007,
                "longitude": longitude - 0.004,
                "distance": 680,
                "address": "ул. Медицинская, 22",
                "capacity": 5000
            },
            {
                "id": "park_1",
                "name": "Центральный парк",
                "type": "park",
                "latitude": latitude - 0.002,
                "longitude": longitude - 0.001,
                "distance": 250,
                "address": "Парковая аллея",
                "area_ha": 15
            },
            {
                "id": "shop_1",
                "name": "Продуктовый магазин",
                "type": "shop",
                "latitude": latitude + 0.001,
                "longitude": longitude - 0.006,
                "distance": 350,
                "address": "ул. Магазинная, 5",
                "area_m2": 200
            }
        ]

        # Фильтруем по радиусу (упрощенная фильтрация)
        nearby = []
        for item in mock_data:
            # Простая проверка расстояния (в градусах, не точно)
            lat_diff = abs(item["latitude"] - latitude)
            lng_diff = abs(item["longitude"] - longitude)
            distance_deg = (lat_diff ** 2 + lng_diff ** 2) ** 0.5

            # Примерное соответствие: 0.01 градуса ≈ 1 км
            if distance_deg * 100 <= radius_km:
                nearby.append(item)

        return nearby


# Глобальный экземпляр сервиса
map_service = MapService()
