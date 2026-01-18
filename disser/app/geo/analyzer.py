"""Географический анализатор для КРТ.

Анализирует пространственные взаимосвязи, расстояния и доступность объектов инфраструктуры.
"""

import math
from typing import List, Dict, Tuple, Optional


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Расчет расстояния между двумя точками по формуле гаверсинуса (в километрах)."""
    R = 6371  # Радиус Земли в км

    # Перевод в радианы
    lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
    lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))

    return R * c


def is_within_radius(center_lat: float, center_lon: float,
                    target_lat: float, target_lon: float,
                    radius_km: float) -> bool:
    """Проверяет, находится ли точка в заданном радиусе."""
    distance = calculate_distance(center_lat, center_lon, target_lat, target_lon)
    return distance <= radius_km


def find_objects_within_radius(center_lat: float, center_lon: float,
                              objects: List[Dict], radius_km: float) -> List[Dict]:
    """Находит объекты в заданном радиусе от центра."""
    result = []
    for obj in objects:
        if "lat" in obj and "lon" in obj:
            if is_within_radius(center_lat, center_lon, obj["lat"], obj["lon"], radius_km):
                distance = calculate_distance(center_lat, center_lon, obj["lat"], obj["lon"])
                obj_with_distance = obj.copy()
                obj_with_distance["distance_km"] = round(distance, 2)
                result.append(obj_with_distance)
    return result


def calculate_accessibility_score(site_lat: float, site_lon: float,
                                 infrastructure: List[Dict],
                                 weights: Dict[str, float] = None) -> float:
    """Расчет индекса доступности инфраструктуры."""
    if weights is None:
        weights = {
            "school": 0.3,
            "park": 0.2,
            "metro": 0.3,
            "hospital": 0.2
        }

    score = 0.0
    total_weight = 0.0

    for obj in infrastructure:
        obj_type = obj.get("type", "")
        weight = weights.get(obj_type, 0.1)

        # Инвертированная дистанция (чем ближе, тем лучше)
        distance = obj.get("distance_km", 10.0)
        if distance > 0:
            accessibility = 1.0 / (1.0 + distance/5.0)  # Нормализация
            score += accessibility * weight
            total_weight += weight

    if total_weight > 0:
        score /= total_weight

    return round(score, 3)


def analyze_terrain_suitability(site_lat: float, site_lon: float,
                               terrain_data: Dict = None) -> Dict:
    """Анализ пригодности территории для застройки."""
    # Фиктивный анализ (в реальности интегрировать с GIS данными)
    if terrain_data is None:
        terrain_data = {
            "slope": 5.0,  # уклон в градусах
            "soil_type": "глинистый",
            "groundwater_level": 2.0,  # метры
            "seismic_activity": 6.0  # баллы
        }

    suitability_score = 1.0

    # Оценка уклона (лучше плоская территория)
    if terrain_data["slope"] > 10:
        suitability_score *= 0.7
    elif terrain_data["slope"] > 5:
        suitability_score *= 0.85

    # Оценка грунта
    soil_scores = {
        "песчаный": 1.0,
        "глинистый": 0.8,
        "торфяной": 0.6
    }
    suitability_score *= soil_scores.get(terrain_data["soil_type"], 0.8)

    # Оценка сейсмики
    if terrain_data["seismic_activity"] > 7:
        suitability_score *= 0.5
    elif terrain_data["seismic_activity"] > 5:
        suitability_score *= 0.8

    return {
        "suitability_score": round(suitability_score, 3),
        "terrain_analysis": terrain_data,
        "recommendations": _generate_terrain_recommendations(terrain_data)
    }


def _generate_terrain_recommendations(terrain_data: Dict) -> List[str]:
    """Генерирует рекомендации по территории."""
    recommendations = []

    if terrain_data.get("slope", 0) > 10:
        recommendations.append("Высокий уклон - рассмотреть террасирование")
    if terrain_data.get("soil_type") == "торфяной":
        recommendations.append("Торфяной грунт - требуется специальное основание")
    if terrain_data.get("seismic_activity", 0) > 7:
        recommendations.append("Высокая сейсмичность - усиленное армирование")

    return recommendations


def optimize_location_alternatives(site_options: List[Dict],
                                 infrastructure: List[Dict],
                                 weights: Dict = None) -> Dict:
    """Оптимизация выбора локации из альтернатив."""
    if weights is None:
        weights = {
            "accessibility": 0.4,
            "terrain": 0.3,
            "costs": 0.3
        }

    scored_options = []

    for option in site_options:
        lat, lon = option.get("lat", 0), option.get("lon", 0)

        # Расчет доступности
        nearby_objects = find_objects_within_radius(lat, lon, infrastructure, 5.0)
        accessibility_score = calculate_accessibility_score(lat, lon, nearby_objects)

        # Анализ территории (фиктивный)
        terrain_score = analyze_terrain_suitability(lat, lon)["suitability_score"]

        # Оценка стоимости (фиктивная, на основе доступности)
        cost_score = 1.0 - (accessibility_score * 0.3)  # Лучше доступность = выше стоимость

        # Итоговый скор
        total_score = (
            weights["accessibility"] * accessibility_score +
            weights["terrain"] * terrain_score +
            weights["costs"] * cost_score
        )

        scored_options.append({
            **option,
            "accessibility_score": accessibility_score,
            "terrain_score": terrain_score,
            "cost_score": cost_score,
            "total_score": round(total_score, 3)
        })

    # Лучший вариант
    best_option = max(scored_options, key=lambda x: x["total_score"])

    return {
        "options": scored_options,
        "best_option": best_option,
        "recommendation": f"Рекомендуется вариант '{best_option.get('name', 'Неизвестный')}' с итоговым скором {best_option['total_score']}"
    }


# Новые функции для карт согласно ТЗ


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Расчет расстояния между двумя точками по формуле гаверсинуса (в метрах)."""
    R = 6371000  # Радиус Земли в метрах

    # Перевод в радианы
    lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
    lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))

    return round(R * c, 2)


def find_objects_within_radius(lat: float, lon: float, radius_m: int, types: list[str]) -> list[dict]:
    """Находит объекты инфраструктуры в заданном радиусе.

    Пока возвращает фиктивные объекты из локального списка.
    Структура как NearbyObject.
    """
    # Фиктивные объекты инфраструктуры (Москва, примерные координаты)
    mock_objects = [
        {"id": "1", "type": "school", "name": "Школа №1", "lat": 55.7558, "lon": 37.6173},
        {"id": "2", "type": "kindergarten", "name": "Детский сад №1", "lat": 55.7560, "lon": 37.6180},
        {"id": "3", "type": "clinic", "name": "Поликлиника №1", "lat": 55.7555, "lon": 37.6165},
        {"id": "4", "type": "park", "name": "Парк Победы", "lat": 55.7565, "lon": 37.6190},
        {"id": "5", "type": "metro", "name": "Арбатская", "lat": 55.7520, "lon": 37.6175},
        {"id": "6", "type": "sport", "name": "Стадион Лужники", "lat": 55.7150, "lon": 37.5540},
        {"id": "7", "type": "retail", "name": "ТЦ ГУМ", "lat": 55.7548, "lon": 37.6218},
        {"id": "8", "type": "school", "name": "Лицей №2", "lat": 55.7570, "lon": 37.6200},
        {"id": "9", "type": "clinic", "name": "Больница №2", "lat": 55.7540, "lon": 37.6150},
        {"id": "10", "type": "park", "name": "Парк Сокольники", "lat": 55.7920, "lon": 37.6790},
    ]

    result = []
    for obj in mock_objects:
        if obj["type"] in types:
            distance_m = haversine_m(lat, lon, obj["lat"], obj["lon"])
            if distance_m <= radius_m:
                result.append({
                    "id": obj["id"],
                    "type": obj["type"],
                    "name": obj["name"],
                    "lat": obj["lat"],
                    "lon": obj["lon"],
                    "distance_m": int(distance_m)
                })

    return result


def cadastral_lookup(cad: str) -> dict:
    """Поиск кадастрового участка.

    Пока mock: возвращает прямоугольник + centroid и area_ha.
    """
    # Mock данные - возвращаем прямоугольник в районе Москвы
    base_lat, base_lon = 55.7558, 37.6173  # Красная площадь

    # Создаем простой прямоугольник (GeoJSON)
    polygon_geojson = {
        "type": "Feature",
        "geometry": {
            "type": "Polygon",
            "coordinates": [[
                [base_lon - 0.01, base_lat - 0.005],
                [base_lon + 0.01, base_lat - 0.005],
                [base_lon + 0.01, base_lat + 0.005],
                [base_lon - 0.01, base_lat + 0.005],
                [base_lon - 0.01, base_lat - 0.005]
            ]]
        }
    }

    centroid = {"lat": base_lat, "lon": base_lon}
    area_ha = 8.4  # Фиктивная площадь из тестовых данных

    return {
        "polygonGeoJSON": polygon_geojson,
        "centroid": centroid,
        "area_ha": area_ha
    }


# Функции для оценки инфраструктурных дефицитов


NORM_MINUTES = {
    'school': 10,
    'kindergarten': 10,
    'clinic': 15,
    'park': 15,
    'metro': 15,
    'sport': 15,
    'retail': 10
}


def deficit_score(objects: list[dict]) -> dict:
    """
    На вход — список объектов из nearby с полем distance_m.
    На выход — dict вида {'school': 0..1, 'clinic': 0..1, ...}, где 1 = сильный дефицит.
    Формула: D_i = max(0, 1 - distance_min / (norm_minutes*80м/мин))
    """
    # Группируем объекты по типу
    objects_by_type = {}
    for obj in objects:
        obj_type = obj.get("type", "")
        if obj_type not in objects_by_type:
            objects_by_type[obj_type] = []
        objects_by_type[obj_type].append(obj)

    deficits = {}

    for obj_type, norm_minutes in NORM_MINUTES.items():
        # Находим минимальное расстояние для типа
        distances = [obj.get("distance_m", 10000) for obj in objects_by_type.get(obj_type, [])]
        min_distance = min(distances) if distances else 10000  # Если нет объектов, большое расстояние

        # Нормативное расстояние в метрах (80 м/мин * минуты)
        norm_distance_m = norm_minutes * 80

        # Дефицит: 0 = отлично, 1 = очень плохо
        deficit = max(0.0, min(1.0, 1.0 - (min_distance / norm_distance_m)))
        deficits[obj_type] = round(deficit, 3)

    return deficits