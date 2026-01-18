"""Тесты финансовой модели КРТ."""

import pytest
from backend.modules.optimizer.model_runner import run_model
from app.finance.schema import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance


class TestFinancialModel:
    """Тесты базовой финансовой модели."""

    @pytest.fixture
    def sample_request(self) -> CalcRequest:
        """Фикстура с примером корректного запроса."""
        return CalcRequest(
            site=Site(
                name="Тестовый участок",
                address="Москва, Красная площадь",
                cad_number="77:04:0003006:5823",
                ownership="собственность",
                area_ga=8.4,
                density_m2_per_ga=30000,
                lat=55.7558,
                lon=37.6173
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

    def test_run_model_returns_valid_structure(self, sample_request):
        """run_model возвращает корректную структуру данных."""
        result = run_model(sample_request)

        # Проверяем наличие основных ключей
        required_keys = ['periodicity', 'horizon_periods', 'areas', 'streams', 'kpi']
        for key in required_keys:
            assert key in result, f"Отсутствует ключ {key}"

        # Проверяем KPI
        kpi = result['kpi']
        required_kpi_keys = ['npv', 'irr', 'roi', 'payback_period', 'revenue_total', 'capex_total']
        for key in required_kpi_keys:
            assert key in kpi, f"Отсутствует KPI {key}"
            assert isinstance(kpi[key], (int, float)), f"KPI {key} должен быть числом"

    def test_run_model_positive_irr(self, sample_request):
        """IRR должен быть положительным при нормальных данных."""
        result = run_model(sample_request)
        irr = result['kpi']['irr']

        assert irr > 0, f"IRR должен быть положительным, получено {irr}"
        assert irr > 0.05, f"IRR слишком низкий: {irr}, ожидается > 5%"

    def test_run_model_positive_npv(self, sample_request):
        """NPV должен быть положительным при нормальных данных."""
        result = run_model(sample_request)
        npv = result['kpi']['npv']

        assert npv > 0, f"NPV должен быть положительным, получено {npv}"

    def test_run_model_reasonable_roi(self, sample_request):
        """ROI должен быть в разумных пределах."""
        result = run_model(sample_request)
        roi = result['kpi']['roi']

        assert 0 < roi < 2, f"ROI должен быть между 0 и 2, получено {roi}"

    def test_run_model_payback_period(self, sample_request):
        """Срок окупаемости должен быть разумным."""
        result = run_model(sample_request)
        payback = result['kpi']['payback_period']

        assert payback > 0, f"Срок окупаемости должен быть положительным, получено {payback}"
        assert payback < 50, f"Срок окупаемости слишком большой: {payback}"

    def test_run_model_streams_structure(self, sample_request):
        """Проверяем структуру денежных потоков."""
        result = run_model(sample_request)
        streams = result['streams']

        required_streams = ['revenue', 'capex', 'opex', 'tax', 'fcf']
        for stream_name in required_streams:
            assert stream_name in streams, f"Отсутствует поток {stream_name}"
            stream = streams[stream_name]
            assert isinstance(stream, list), f"Поток {stream_name} должен быть списком"
            assert len(stream) > 0, f"Поток {stream_name} не должен быть пустым"
            assert all(isinstance(x, (int, float)) for x in stream), f"Все элементы потока {stream_name} должны быть числами"

    def test_run_model_with_site_evaluation(self, sample_request):
        """Тест с оценкой участка (расширенный результат)."""
        from app.analysis.site_eval import evaluate_site

        result = run_model(sample_request)

        # Имитируем добавление оценки участка
        if hasattr(sample_request.site, 'lat') and hasattr(sample_request.site, 'lon'):
            site_eval = evaluate_site(sample_request.site.lat, sample_request.site.lon,
                                    {'loc': 0.4, 'attr': 0.4, 'norm': 0.2})
            result['site_index'] = site_eval['site_index']
            result['deficits'] = site_eval['deficits']

            assert 'site_index' in result
            assert 'deficits' in result
            assert 0 <= result['site_index'] <= 1, "site_index должен быть в диапазоне [0, 1]"

    def test_run_model_with_recommendations(self, sample_request):
        """Тест с рекомендациями."""
        from app.analysis.advisor import generate_recommendations

        result = run_model(sample_request)

        # Имитируем добавление рекомендаций
        recommendations = generate_recommendations(result['kpi'], {})
        result['recommendations'] = recommendations

        assert 'recommendations' in result
        assert isinstance(result['recommendations'], list), "recommendations должен быть списком"
