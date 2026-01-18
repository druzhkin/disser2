"""Unit-тесты соответствия диссертационному тексту.

Проверяет:
- Онтологическую полноту модели данных
- Корректность финансовых формул
- Нормализацию профилей
- Тестовый сценарий "Южный порт"
"""

import pytest
from app.finance.schema import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
from app.finance.areas import compute_areas
from app.finance.metrics import npv, irr, payback, roi
from app.finance.profiles import build_profile
from backend.modules.optimizer.model_runner import run_model


class TestDissertationCompliance:
    """Тесты соответствия диссертационному тексту."""

    def test_ontology_completeness(self):
        """Проверка полноты онтологической модели (глава 2.3.1)."""
        # Создаем тестовый объект согласно диссертации
        site = Site(
            name="Южный порт",
            address="г. Москва",
            cad_number="77:04:0003006:5823",
            ownership="собственность",
            area_ga=8.4,
            density_m2_per_ga=30000
        )

        mix = Mix(
            residential_share=0.7,
            commercial_share=0.2,
            social_share=0.1,
            sellable_ratio_res=1.0,
            sellable_ratio_com=0.8,
            parking_count=0,
            parking_price=0
        )

        price = Price(
            residential_per_m2=350000,
            commercial_per_m2=400000,
            other_items=[]
        )

        cost = Cost(
            residential_per_m2=160000,
            commercial_per_m2=140000,
            infra_lump_sum=500000000,
            land_lump_sum=200000000,
            soft_cost_pct_of_hard=0.05,
            opex_pct_of_revenue=0.02,
            opex_fixed_per_period=0
        )

        calendar = Calendar(
            periodicity="quarter",
            horizon_periods=20,
            sales_profile="s_curve",
            capex_profile="frontloaded",
            collections_lag_periods=1,
            costs_start_period=1,
            sales_start_period=5
        )

        finance = Finance(
            discount_rate=0.12,
            include_tax=False,
            tax_profit_pct=0.0
        )

        # Создаем полный объект запроса
        request = CalcRequest(
            site=site,
            mix=mix,
            price=price,
            cost=cost,
            calendar=calendar,
            finance=finance
        )

        # Проверяем, что все поля присутствуют и валидны
        assert request.site.area_ga == 8.4
        assert request.mix.residential_share == 0.7
        assert request.price.residential_per_m2 == 350000
        assert request.calendar.periodicity == "quarter"

    def test_financial_formulas_accuracy(self):
        """Верификация финансовых формул (глава 3.3)."""
        # Тест NPV: Σ CFₜ / (1+r)^t
        cf = [-100, 60, 60]  # простой поток
        rate = 0.1
        npv_result = npv(rate, cf)

        # Ручной расчет: -100 + 60/1.1 + 60/1.1² = -100 + 54.55 + 49.59 = 3.756
        expected = 3.756
        assert abs(npv_result - expected) < 0.01

        # Тест IRR: решение NPV(r) = 0
        irr_result = irr(cf)
        # Для потока [-100, 60, 60] IRR ≈ 0.13
        assert abs(irr_result - 0.13) < 0.01

        # Тест Payback
        payback_result = payback([-50, -30, 40, 50, 60])
        assert payback_result == 4  # Окупается на 4-м периоде

        # Тест ROI
        roi_result = roi(1000, 800)
        expected_roi = (1000 - 800) / 800  # 200/800 = 0.25
        assert abs(roi_result - expected_roi) < 0.001

    def test_profiles_normalization(self):
        """Проверка нормализации профилей (глава 2.3.1)."""
        # Тест s_curve профиля
        profile = build_profile("s_curve", 5)
        assert len(profile) == 5
        assert abs(sum(profile) - 1.0) < 1e-6  # Сумма должна быть 1.0
        assert all(w >= 0 for w in profile)  # Все веса неотрицательны

        # Тест linear профиля
        linear_profile = build_profile("linear", 4)
        expected_linear = [0.25, 0.25, 0.25, 0.25]  # Равномерное распределение
        assert linear_profile == expected_linear

        # Тест frontloaded профиля
        front_profile = build_profile("frontloaded", 3)
        assert len(front_profile) == 3
        assert front_profile[0] > front_profile[1] > front_profile[2]  # Убывание
        assert abs(sum(front_profile) - 1.0) < 1e-6

    def test_areas_calculation(self):
        """Проверка расчета площадей (глава 3.2)."""
        # Создаем тестовый запрос
        request = CalcRequest(
            site=Site(name="Test", address="Test", cad_number="123", ownership="собственность",
                     area_ga=10.0, density_m2_per_ga=20000),
            mix=Mix(residential_share=0.6, commercial_share=0.3, social_share=0.1,
                   sellable_ratio_res=0.9, sellable_ratio_com=0.8, parking_count=0, parking_price=0),
            price=Price(residential_per_m2=300000, commercial_per_m2=400000, other_items=[]),
            cost=Cost(residential_per_m2=150000, commercial_per_m2=120000,
                     infra_lump_sum=100000000, land_lump_sum=50000000,
                     soft_cost_pct_of_hard=0.05, opex_pct_of_revenue=0.02, opex_fixed_per_period=0),
            calendar=Calendar(periodicity="year", horizon_periods=5, sales_profile="linear",
                            capex_profile="linear", collections_lag_periods=0,
                            costs_start_period=1, sales_start_period=1),
            finance=Finance(discount_rate=0.1, include_tax=False, tax_profit_pct=0.0)
        )

        areas = compute_areas(request)

        # GFA = area_ga × density = 10.0 × 20000 = 200,000 м²
        assert abs(areas["gfa_total"] - 200000) < 1

        # res_total = 200000 × 0.6 = 120,000 м²
        assert abs(areas["res_total"] - 120000) < 1

        # res_sell = 120000 × 0.9 = 108,000 м²
        assert abs(areas["res_sell"] - 108000) < 1

    def test_south_port_scenario(self):
        """Тестовый сценарий 'Южный порт' из диссертации (глава 3.5)."""
        # Параметры из диссертации
        request = CalcRequest(
            site=Site(name="Южный порт", address="г. Москва, Южнопортовая, д. 21",
                     cad_number="77:04:0003006:5823", ownership="собственность",
                     area_ga=8.4, density_m2_per_ga=30000),
            mix=Mix(residential_share=0.7, commercial_share=0.2, social_share=0.1,
                   sellable_ratio_res=1.0, sellable_ratio_com=0.8, parking_count=0, parking_price=0),
            price=Price(residential_per_m2=350000, commercial_per_m2=400000, other_items=[]),
            cost=Cost(residential_per_m2=160000, commercial_per_m2=140000,
                     infra_lump_sum=500000000, land_lump_sum=200000000,
                     soft_cost_pct_of_hard=0.05, opex_pct_of_revenue=0.02, opex_fixed_per_period=0),
            calendar=Calendar(periodicity="quarter", horizon_periods=20, sales_profile="s_curve",
                            capex_profile="frontloaded", collections_lag_periods=1,
                            costs_start_period=1, sales_start_period=5),
            finance=Finance(discount_rate=0.12, include_tax=False, tax_profit_pct=0.0)
        )

        result = run_model(request)

        # Проверки из диссертации
        assert result["areas"]["gfa_total"] == 252000  # 8.4 × 30000
        assert result["periodicity"] == "quarter"
        assert result["horizon_periods"] == 20
        assert len(result["streams"]["revenue"]) == 20
        assert len(result["streams"]["fcf"]) == 20

        # Финансовые показатели (текущие значения, будут откалиброваны)
        kpi = result["kpi"]
        assert isinstance(kpi["npv"], (int, float))
        assert isinstance(kpi["irr"], float)
        assert isinstance(kpi["payback_period"], int)
        assert isinstance(kpi["roi"], float)

        # Проверки диапазонов
        assert kpi["irr"] > 0 and kpi["irr"] < 1  # IRR в процентах, но хранится как доля
        assert kpi["roi"] > 0  # ROI должен быть положительным

    def test_multicriteria_profiles(self):
        """Проверка многокритериальных профилей (глава 2.3.1)."""
        # Тест всех типов профилей
        profiles = ["linear", "frontloaded", "backloaded", "s_curve"]

        for profile_type in profiles:
            profile = build_profile(profile_type, 10)
            assert len(profile) == 10
            assert abs(sum(profile) - 1.0) < 1e-6
            assert all(w >= 0 for w in profile)

        # Тест пользовательского массива
        custom_profile = [0.1, 0.2, 0.3, 0.4]
        normalized = build_profile(custom_profile, 4)
        assert normalized == custom_profile  # Должен остаться без изменений если сумма=1

    def test_validation_rules(self):
        """Проверка правил валидации из диссертации."""
        from app.core.errors import ValidationError

        # Тест суммы долей = 100%
        with pytest.raises(ValidationError):
            Mix(
                residential_share=0.8,
                commercial_share=0.3,  # Сумма = 1.1 > 1.0
                social_share=0.1,
                sellable_ratio_res=1.0,
                sellable_ratio_com=0.8,
                parking_count=0,
                parking_price=0
            )

        # Корректная сумма долей
        mix = Mix(
            residential_share=0.7,
            commercial_share=0.2,
            social_share=0.1,  # Сумма = 1.0
            sellable_ratio_res=1.0,
            sellable_ratio_com=0.8,
            parking_count=0,
            parking_price=0
        )
        assert mix.residential_share == 0.7

    def test_cashflow_calculation(self):
        """Проверка расчета Cash Flow (глава 3.3)."""
        from app.finance.revenue import revenue_stream
        from app.finance.costs import capex_stream, opex_stream, tax_stream
        from app.finance.cashflow import fcf_stream

        # Создаем простой тестовый сценарий
        request = CalcRequest(
            site=Site(name="Test", address="Test", cad_number="123", ownership="собственность",
                     area_ga=1.0, density_m2_per_ga=1000),
            mix=Mix(residential_share=1.0, commercial_share=0.0, social_share=0.0,
                   sellable_ratio_res=1.0, sellable_ratio_com=0.0, parking_count=0, parking_price=0),
            price=Price(residential_per_m2=1000, commercial_per_m2=0, other_items=[]),
            cost=Cost(residential_per_m2=500, commercial_per_m2=0,
                     infra_lump_sum=0, land_lump_sum=0,
                     soft_cost_pct_of_hard=0.0, opex_pct_of_revenue=0.1, opex_fixed_per_period=0),
            calendar=Calendar(periodicity="year", horizon_periods=3, sales_profile="linear",
                            capex_profile="linear", collections_lag_periods=0,
                            costs_start_period=1, sales_start_period=1),
            finance=Finance(discount_rate=0.1, include_tax=False, tax_profit_pct=0.0)
        )

        areas = compute_areas(request)
        revenue = revenue_stream(request, areas)
        capex = capex_stream(request, areas)
        opex = opex_stream(request, revenue)
        tax = tax_stream(request, revenue, capex, opex)
        fcf = fcf_stream(revenue, capex, opex, tax)

        # Проверяем, что FCF = Revenue - CAPEX - OPEX - Tax
        for i in range(len(fcf)):
            expected_fcf = revenue[i] - capex[i] - opex[i] - tax[i]
            assert abs(fcf[i] - expected_fcf) < 1e-6

    @pytest.mark.parametrize("periodicity", ["year", "quarter", "month"])
    def test_periodicity_support(self, periodicity):
        """Проверка поддержки разных периодичностей."""
        request = CalcRequest(
            site=Site(name="Test", address="Test", cad_number="123", ownership="собственность",
                     area_ga=1.0, density_m2_per_ga=1000),
            mix=Mix(residential_share=1.0, commercial_share=0.0, social_share=0.0,
                   sellable_ratio_res=1.0, sellable_ratio_com=0.0, parking_count=0, parking_price=0),
            price=Price(residential_per_m2=1000, commercial_per_m2=0, other_items=[]),
            cost=Cost(residential_per_m2=500, commercial_per_m2=0,
                     infra_lump_sum=0, land_lump_sum=0,
                     soft_cost_pct_of_hard=0.0, opex_pct_of_revenue=0.0, opex_fixed_per_period=0),
            calendar=Calendar(periodicity=periodicity, horizon_periods=5, sales_profile="linear",
                            capex_profile="linear", collections_lag_periods=0,
                            costs_start_period=1, sales_start_period=1),
            finance=Finance(discount_rate=0.1, include_tax=False, tax_profit_pct=0.0)
        )

        result = run_model(request)

        # Проверяем соответствие периодичности
        assert result["periodicity"] == periodicity
        assert result["horizon_periods"] == 5

        # Длина массивов всегда равна horizon_periods=5, независимо от periodicity
        assert len(result["streams"]["revenue"]) == 5
        assert len(result["streams"]["capex"]) == 5
        assert len(result["streams"]["fcf"]) == 5