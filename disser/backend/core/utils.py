import uuid
import json
import os
from typing import Any, Dict, List
from datetime import datetime


def generate_uuid() -> str:
    """Генерирует уникальный идентификатор"""
    return str(uuid.uuid4())


def safe_float(value: Any, default: float = 0.0) -> float:
    """Безопасное преобразование в float"""
    try:
        return float(value) if value is not None else default
    except (ValueError, TypeError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Безопасное преобразование в int"""
    try:
        return int(value) if value is not None else default
    except (ValueError, TypeError):
        return default


def normalize_types(obj: Any) -> Any:
    """Рекурсивно нормализует типы numpy/python для JSON сериализации"""
    if isinstance(obj, dict):
        return {k: normalize_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [normalize_types(item) for item in obj]
    elif hasattr(obj, 'item'):  # numpy types
        return obj.item()
    elif isinstance(obj, (int, float, str, bool)) or obj is None:
        return obj
    else:
        return str(obj)  # fallback


def load_json_file(filepath: str, default: Any = None) -> Any:
    """Загружает JSON файл"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
    return default or {}


def save_json_file(filepath: str, data: Any) -> bool:
    """Сохраняет JSON файл"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        return False


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Вычисляет расстояние между двумя точками в километрах (формула Haversine)"""
    from math import radians, cos, sin, asin, sqrt

    # Преобразуем в радианы
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

    # Разница координат
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    # Формула Haversine
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))

    # Радиус Земли в километрах
    r = 6371

    return c * r


def timestamp_to_datetime(timestamp: float) -> str:
    """Преобразует timestamp в читаемую дату"""
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')


def validate_project_structure(data: Dict) -> List[str]:
    """Валидирует структуру входных данных проекта"""
    errors = []

    required_fields = ['site', 'structure', 'prices', 'costs', 'calendar', 'finance']
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")

    if 'site' in data:
        site = data['site']
        if not isinstance(site, dict):
            errors.append("site must be an object")
        elif 'name' not in site or 'cadNumber' not in site:
            errors.append("site must have name and cadNumber")

    if 'structure' in data:
        if not isinstance(data['structure'], list):
            errors.append("structure must be an array")
        elif len(data['structure']) == 0:
            errors.append("structure cannot be empty")

    return errors
