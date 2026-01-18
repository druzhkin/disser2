"""Оценка привлекательности участка с использованием инфраструктурных дефицитов."""

from .ahp import normalize_weights, site_score
from app.geo.analyzer import find_objects_within_radius, deficit_score


def evaluate_site(lat: float, lon: float, weights: dict[str, float]) -> dict:
    """Оценка привлекательности участка на основе инфраструктуры.

    Args:
        lat, lon: Координаты участка
        weights: Нормализованные веса критериев МАИ {'loc': float, 'attr': float, 'norm': float}

    Returns:
        dict с полями:
        - deficits: {тип_инфраструктуры: дефицит_0_1}
        - site_index: комплексный индекс привлекательности (0-1)
    """
    # Получаем объекты инфраструктуры в радиусе 2 км
    objs = find_objects_within_radius(lat, lon, 2000, [
        "school", "kindergarten", "clinic", "park", "metro", "sport", "retail"
    ])

    # Рассчитываем дефициты
    deficits = deficit_score(objs)

    # Вычисляем компоненты комплексного индекса
    # loc: локационная привлекательность (фиктивно = 1, можно улучшить)
    loc_score = 1.0

    # attr: аттрактивность окружения = 1 - средний дефицит
    attr_score = 1.0 - (sum(deficits.values()) / len(deficits)) if deficits else 0.5

    # norm: нормативная обеспеченность = 1 - дефицит школы (как ключевого показателя)
    norm_score = 1.0 - deficits.get('school', 0.5)

    # Комплексный индекс по МАИ
    site_index = site_score(loc_score, attr_score, norm_score, weights)

    return {
        "deficits": deficits,
        "site_index": site_index
    }
