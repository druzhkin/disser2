"""Метод анализа иерархий (AHP) для оценки привлекательности участка."""

from typing import Dict


def normalize_weights(weights: Dict[str, float]) -> Dict[str, float]:
    """Нормализует веса критериев (сумма = 1.0)."""
    total = sum(weights.values())
    if total == 0:
        # Равные веса если все нули
        num_criteria = len(weights)
        equal_weight = 1.0 / num_criteria
        return {k: equal_weight for k in weights.keys()}

    return {k: v / total for k, v in weights.items()}


def site_score(loc: float, attr: float, norm: float, weights: Dict[str, float]) -> float:
    """Расчет комплексного индекса привлекательности участка.

    Args:
        loc: Локационная привлекательность (0-1)
        attr: Аттрактивность окружения (0-1)
        norm: Нормативная обеспеченность (0-1)
        weights: Нормализованные веса критериев {'loc': float, 'attr': float, 'norm': float}

    Returns:
        Комплексный индекс (0-1), где 1 = максимальная привлекательность
    """
    # Нормализуем входные параметры (убедимся что они в диапазоне 0-1)
    loc = max(0.0, min(1.0, loc))
    attr = max(0.0, min(1.0, attr))
    norm = max(0.0, min(1.0, norm))

    # Расчет взвешенной суммы
    score = (
        weights.get('loc', 1/3) * loc +
        weights.get('attr', 1/3) * attr +
        weights.get('norm', 1/3) * norm
    )

    return round(score, 3)
