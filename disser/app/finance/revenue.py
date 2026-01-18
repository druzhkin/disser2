"""Расчёт потока выручки с учётом профилей, лагов и стартов продаж."""

from typing import List

from .schema import CalcRequest
from .profiles import build_profile


def _shift_right(vec: List[float], k: int) -> List[float]:
    """Сдвигает вектор вправо на k позиций, обрезая по длине."""
    if k <= 0:
        return vec[:]
    return [0.0] * k + vec


def revenue_stream(inp: CalcRequest, areas: dict) -> List[float]:
    """Вычисляет поток выручки по периодам.

    Учитывает:
    - Профиль продаж
    - Лаг инкассации
    - Старт продаж

    Returns:
        Список revenue[t] длиной horizon_periods
    """
    n = inp.calendar.horizon_periods

    # Брутто-выручка по типам
    rev_res = areas["res_sell"] * inp.price.residential_per_m2
    rev_com = areas["com_sell"] * inp.price.commercial_per_m2
    rev_parking = inp.mix.parking_count * inp.mix.parking_price
    rev_other = sum(item.qty * item.unit_price for item in inp.price.other_items)

    total_revenue = rev_res + rev_com + rev_parking + rev_other

    # Профиль продаж
    sales_weights = build_profile(inp.calendar.sales_profile, n)
    revenue_raw = [total_revenue * w for w in sales_weights]

    # Сдвиг на старт продаж (sales_start_period - 1)
    start_shift = inp.calendar.sales_start_period - 1
    revenue_shifted = _shift_right(revenue_raw, start_shift)

    # Лаг инкассации
    lag_shift = inp.calendar.collections_lag_periods
    revenue_final = _shift_right(revenue_shifted, lag_shift)

    # Обрезаем до horizon_periods
    return revenue_final[:n]

