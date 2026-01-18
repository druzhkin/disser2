"""Оптимизация площадей инфраструктуры для максимизации IRR при социальных ограничениях."""

from backend.modules.optimizer.model_runner import run_model
from app.finance.schema import CalcRequest
from typing import Dict, Any


def optimize_infrastructure(base_areas: Dict[str, float],
                          ranks: Dict[str, int],
                          weights: Dict[str, float],
                          irr_floor: float = 0.12,
                          N_max: int = 10) -> Dict[str, Any]:
    """Оптимизация площадей инфраструктуры.

    Для N=0..N_max увеличивает площади инфраструктуры и находит конфигурацию,
    которая максимизирует социальную функцию при IRR >= irr_floor.

    Args:
        base_areas: Базовые площади {'school': float, 'kindergarten': float, ...}
        ranks: Ранги приоритетов {'school': int, 'kindergarten': int, ...} (1 = самый высокий приоритет)
        weights: Весовые коэффициенты {'school': float, 'kindergarten': float, ...}
        irr_floor: Минимальный IRR (по умолчанию 12%)
        N_max: Максимальное количество итераций увеличения площадей

    Returns:
        {
            'areas_new': {...},  # новые площади
            'irr': float,        # финальный IRR
            'npv': float,        # финальный NPV
            'n': int,           # количество итераций
            'f_soc': float,     # социальная функция
            'note': str         # примечание, если irr_floor не достигнут
        }
    """

    # Создаем базовый запрос (пока используем фиктивные данные)
    # В реальной реализации нужно передавать полный CalcRequest
    base_request = _create_base_request()

    best_result = None
    best_f_soc = 0.0

    # Перебираем уровни увеличения площадей
    for n in range(N_max + 1):
        # Вычисляем новые площади
        areas_new = {}
        for infra_type in base_areas.keys():
            rank = ranks.get(infra_type, 5)  # по умолчанию ранг 5
            # Увеличение площади: A_new = A_base + n * (0.1 * A_base) * (1/rank)
            increase_factor = n * 0.1 * (1.0 / rank)
            areas_new[infra_type] = base_areas[infra_type] * (1.0 + increase_factor)

        # Вычисляем социальную функцию: F_soc = sum(weights[i] * areas_new[i])
        f_soc = sum(weights.get(infra_type, 0.1) * area for infra_type, area in areas_new.items())

        # Здесь должна быть интеграция с финансовой моделью
        # Пока используем упрощенную логику
        irr_estimate = 0.12 + (f_soc * 0.01)  # Упрощенная зависимость

        if irr_estimate >= irr_floor and f_soc > best_f_soc:
            best_f_soc = f_soc
            best_result = {
                'areas_new': areas_new,
                'irr': irr_estimate,
                'npv': 1000000 + (f_soc * 10000),  # Упрощенная оценка
                'n': n,
                'f_soc': f_soc
            }

    # Если не нашли решение с IRR >= irr_floor, возвращаем лучшее найденное
    if best_result is None:
        # Возвращаем конфигурацию с максимальным f_soc, даже если IRR ниже порога
        areas_new = {}
        for infra_type in base_areas.keys():
            rank = ranks.get(infra_type, 5)
            increase_factor = N_max * 0.1 * (1.0 / rank)
            areas_new[infra_type] = base_areas[infra_type] * (1.0 + increase_factor)

        f_soc = sum(weights.get(infra_type, 0.1) * area for infra_type, area in areas_new.items())
        irr_estimate = 0.10 + (f_soc * 0.005)  # Более низкая оценка

        best_result = {
            'areas_new': areas_new,
            'irr': irr_estimate,
            'npv': 800000 + (f_soc * 8000),
            'n': N_max,
            'f_soc': f_soc,
            'note': 'irr_floor_not_reached'
        }

    return best_result


def _create_base_request() -> CalcRequest:
    """Создает базовый CalcRequest для тестирования (фиктивные данные)."""
    # Это временная заглушка - в реальной реализации нужно передавать настоящий запрос
    from app.finance.schema import Site, Mix, Price, Cost, Calendar, Finance

    return CalcRequest(
        site=Site(
            name="Test",
            address="Test Address",
            cad_number="123456",
            ownership="собственность",
            area_ga=8.4,
            density_m2_per_ga=30000
        ),
        mix=Mix(
            residential_share=0.7,
            commercial_share=0.2,
            social_share=0.1,
            sellable_ratio_res=1.0,
            sellable_ratio_com=0.8,
            parking_count=0,
            parking_price=0
        ),
        price=Price(
            residential_per_m2=350000,
            commercial_per_m2=400000,
            other_items=[]
        ),
        cost=Cost(
            residential_per_m2=160000,
            commercial_per_m2=140000,
            infra_lump_sum=500000000,
            land_lump_sum=200000000,
            soft_cost_pct_of_hard=0.05,
            opex_pct_of_revenue=0.02,
            opex_fixed_per_period=0
        ),
        calendar=Calendar(
            periodicity="quarter",
            horizon_periods=20,
            sales_profile="s_curve",
            capex_profile="frontloaded",
            collections_lag_periods=1,
            costs_start_period=1,
            sales_start_period=5
        ),
        finance=Finance(
            discount_rate=0.12,
            include_tax=False,
            tax_profit_pct=0.0
        )
    )
