"""Генераторы профилей распределения."""

from typing import List, Union
import math


def _normalize(weights: List[float]) -> List[float]:
    """Нормализует список весов к сумме 1.0."""
    s = sum(weights)
    if s <= 0:
        n = len(weights)
        return [1.0 / n] * n
    return [w / s for w in weights]


def _stretch_profile(base: List[float], n: int) -> List[float]:
    """Растягивает базовый профиль (как PDF) длины m до длины n через
    интерполяцию CDF и последующее дифференцирование."""
    if n <= 0:
        return []
    if n == len(base):
        return _normalize(base[:])
    if len(base) == 1:
        return [1.0] + [0.0] * (n - 1)

    # Строим CDF исходного профиля на узлах j/m
    m = len(base)
    base_norm = _normalize(base)
    cdf = []
    acc = 0.0
    for w in base_norm:
        acc += w
        cdf.append(acc)

    # Интерполируем CDF на равномерной сетке i/n
    def interp(x: float) -> float:
        # x in (0,1]
        pos = x * m
        j = max(1, min(m, int(math.ceil(pos))))
        j0 = j - 1
        x0 = j0 / m
        x1 = j / m
        y0 = cdf[j0 - 1] if j0 - 1 >= 0 else 0.0
        y1 = cdf[j - 1]
        if x1 == x0:
            return y1
        t = (x - x0) / (x1 - x0)
        return y0 + t * (y1 - y0)

    cdf_n = [interp(i / n) for i in range(1, n + 1)]
    pdf_n = [cdf_n[0]] + [cdf_n[i] - cdf_n[i - 1] for i in range(1, n)]
    return _normalize(pdf_n)


def _s_curve_weights(n: int, k: float = 1.2) -> List[float]:
    """Генерирует S-curve профиль (логистическая кривая)."""
    if n <= 0:
        return []
    xs = [(i - (n + 1) / 2) / (n / 2) for i in range(1, n + 1)]
    cdf = [1.0 / (1.0 + math.exp(-k * x)) for x in xs]
    diffs = [cdf[0]] + [cdf[i] - cdf[i - 1] for i in range(1, n)]
    return _normalize(diffs)


def build_profile(kind_or_array: Union[str, List[float]], n: int) -> List[float]:
    """Строит профиль распределения длиной n.

    Args:
        kind_or_array: тип профиля ("linear", "frontloaded", "backloaded", "s_curve")
                       или список весов (будет нормализован)
        n: длина результирующего профиля

    Returns:
        Список весов длиной n, сумма = 1.0
    """
    if isinstance(kind_or_array, list):
        if len(kind_or_array) != n:
            raise ValueError(f"Длина массива профиля ({len(kind_or_array)}) должна равняться horizon_periods ({n})")
        return _normalize(kind_or_array)

    if kind_or_array == "linear":
        return [1.0 / n] * n
    if kind_or_array == "frontloaded":
        base = [0.60, 0.25, 0.15]
        return _stretch_profile(base, n)
    if kind_or_array == "backloaded":
        base = [0.15, 0.25, 0.60]
        return _stretch_profile(base, n)
    if kind_or_array == "s_curve":
        return _s_curve_weights(n)
    # по умолчанию равномерно
    return [1.0 / n] * n
