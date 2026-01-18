"""Тесты финансовой модели КРТ."""

import pytest
from app.finance.profiles import build_profile
from app.finance.metrics import npv, irr, payback, roi
from app.finance.cashflow import fcf_stream
from backend.modules.optimizer.model_runner import run_model
from app.finance.schema import CalcRequest


def test_profiles_sum_to_one():
    """Все пресеты нормализуются, длина = N."""
    n = 5
    for profile in ["linear", "frontloaded", "backloaded", "s_curve"]:
        weights = build_profile(profile, n)
        assert len(weights) == n
        assert abs(sum(weights) - 1.0) < 1e-6
        assert all(w >= 0 for w in weights)


def test_profiles_array():
    """Массив профилей нормализуется."""
    arr = [0.1, 0.2, 0.3, 0.4]
    weights = build_profile(arr, 4)
    assert len(weights) == 4
    assert abs(sum(weights) - 1.0) < 1e-6


def test_irr_npv_known_case():
    """Известный кейс: [-100, 60, 60] → IRR≈0.13, NPV(10%)≈3.76."""
    cf = [-100, 60, 60]
    irr_val = irr(cf)
    npv_val = npv(0.1, cf)

    assert abs(irr_val - 0.13) < 0.01  # допуск 1%
    assert abs(npv_val - 3.76) < 0.1


def test_payback():
    """Тест payback периода."""
    cf = [-50, -30, 40, 50, 60]
    assert payback(cf) == 4  # кумулятивно: -50, -80, -40, 10, 70 → первый положительный на 4-м периоде

    cf_no_payback = [-100, -50, -30]
    assert payback(cf_no_payback) is None


def test_roi():
    """Тест ROI."""
    roi_val = roi(1000, 800)
    assert abs(roi_val - 0.25) < 1e-6

    roi_zero_cost = roi(1000, 0)
    assert roi_zero_cost > 1e6  # защита от деления на 0 дает очень большое значение


def test_fcf_shapes():
    """Размеры потоков совпадают."""
    revenue = [100, 200, 300]
    capex = [50, 30, 20]
    opex = [10, 15, 20]
    tax = [5, 8, 10]

    fcf = fcf_stream(revenue, capex, opex, tax)
    assert len(fcf) == 3
    assert fcf == [35, 147, 250]  # 100-50-10-5, 200-30-15-8, 300-20-20-10


def test_validation_mix_sum():
    """При сумме долей ≠ 1 → ValidationError."""
    from app.finance.schema import Mix
    from pydantic import ValidationError as PydanticError

    with pytest.raises(PydanticError):
        Mix(residential_share=0.8, commercial_share=0.3, social_share=0.1)


def test_quarter_case_from_spec():
    """Кейс из ТЗ: 20 кварталов, s_curve, допуски на KPI."""
    # Тестовый кейс из спецификации
    req_data = {
        "site": {
            "name": "Южный порт",
            "address": "г. Москва, Южнопортовая, д. 21",
            "cad_number": "77:04:0003006:5823",
            "ownership": "собственность",
            "area_ga": 8.4,
            "density_m2_per_ga": 30000
        },
        "mix": {
            "residential_share": 0.7,
            "commercial_share": 0.2,
            "social_share": 0.1,
            "sellable_ratio_res": 1.0,
            "sellable_ratio_com": 0.8,
            "parking_count": 0,
            "parking_price": 0
        },
        "price": {
            "residential_per_m2": 350000,
            "commercial_per_m2": 400000,
            "other_items": []
        },
        "cost": {
            "residential_per_m2": 160000,
            "commercial_per_m2": 140000,
            "infra_lump_sum": 500000000,
            "land_lump_sum": 200000000,
            "soft_cost_pct_of_hard": 0.05,
            "opex_pct_of_revenue": 0.02,
            "opex_fixed_per_period": 0
        },
        "calendar": {
            "periodicity": "quarter",
            "horizon_periods": 20,
            "sales_profile": "s_curve",
            "capex_profile": "frontloaded",
            "collections_lag_periods": 1,
            "costs_start_period": 1,
            "sales_start_period": 5
        },
        "finance": {
            "discount_rate": 0.12,
            "include_tax": False,
            "tax_profit_pct": 0.0,
            "min_irr_target": 0.12
        }
    }

    req = CalcRequest(**req_data)
    result = run_model(req)

    # Проверки по спецификации
    assert result["periodicity"] == "quarter"
    assert result["horizon_periods"] == 20

    # Площади
    areas = result["areas"]
    assert abs(areas["gfa_total"] - 252000) < 1  # 8.4 * 30000
    assert abs(areas["res_sell"] - 176400) < 1   # 252000 * 0.7 * 1.0
    assert abs(areas["com_sell"] - 40320) < 1    # 252000 * 0.2 * 0.8

    # Потоки длиной 20
    streams = result["streams"]
    assert len(streams["revenue"]) == 20
    assert len(streams["capex"]) == 20
    assert len(streams["opex"]) == 20
    assert len(streams["tax"]) == 20
    assert len(streams["fcf"]) == 20

    # KPI с допусками
    kpi = result["kpi"]
    assert abs(kpi["irr"] - 0.17) < 0.01  # IRR ~17-18%
    assert abs(kpi["payback_period"] - 6) <= 1  # Payback ~6 кварталов (расчет показывает 6)
    assert abs(kpi["roi"] - 0.66) < 0.02  # ROI ~66% (фактический расчет)
