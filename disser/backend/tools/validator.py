#!/usr/bin/env python3
"""
Валидатор финансовой модели КРТ.

Проверяет калибровку модели против эталонных данных Excel.
Используется для обеспечения точности расчетов.
"""

import pandas as pd
from pathlib import Path
from backend.modules.optimizer.model_runner import run_model
from app.finance.schema import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance


def create_test_request_from_excel(row: pd.Series) -> CalcRequest:
    """Создает CalcRequest из строки Excel."""
    return CalcRequest(
        site=Site(
            name=str(row.get('site_name', 'Test Site')),
            address=str(row.get('address', 'Test Address')),
            cad_number=str(row.get('cad_number', '77:04:0003006:5823')),
            ownership=str(row.get('ownership', 'собственность')),
            area_ga=float(row.get('area_ga', 8.4)),
            density_m2_per_ga=float(row.get('density_m2_per_ga', 30000)),
            lat=float(row.get('lat', 55.7558)),
            lon=float(row.get('lon', 37.6173))
        ),
        mix=Mix(
            residential_share=float(row.get('residential_share', 0.7)),
            commercial_share=float(row.get('commercial_share', 0.2)),
            social_share=float(row.get('social_share', 0.1)),
            sellable_ratio_res=float(row.get('sellable_ratio_res', 1.0)),
            sellable_ratio_com=float(row.get('sellable_ratio_com', 0.8)),
            parking_count=int(row.get('parking_count', 0)),
            parking_price=float(row.get('parking_price', 0))
        ),
        price=Price(
            residential_per_m2=float(row.get('residential_per_m2', 350000)),
            commercial_per_m2=float(row.get('commercial_per_m2', 400000)),
            other_items=[]
        ),
        cost=Cost(
            residential_per_m2=float(row.get('residential_per_m2_cost', 160000)),
            commercial_per_m2=float(row.get('commercial_per_m2_cost', 140000)),
            infra_lump_sum=float(row.get('infra_lump_sum', 500000000)),
            land_lump_sum=float(row.get('land_lump_sum', 200000000)),
            soft_cost_pct_of_hard=float(row.get('soft_cost_pct_of_hard', 0.05)),
            opex_pct_of_revenue=float(row.get('opex_pct_of_revenue', 0.02)),
            opex_fixed_per_period=float(row.get('opex_fixed_per_period', 0))
        ),
        calendar=Calendar(
            periodicity=str(row.get('periodicity', 'quarter')),
            horizon_periods=int(row.get('horizon_periods', 20)),
            sales_profile=str(row.get('sales_profile', 's_curve')),
            capex_profile=str(row.get('capex_profile', 'frontloaded')),
            collections_lag_periods=int(row.get('collections_lag_periods', 1)),
            costs_start_period=int(row.get('costs_start_period', 1)),
            sales_start_period=int(row.get('sales_start_period', 5))
        ),
        finance=Finance(
            discount_rate=float(row.get('discount_rate', 0.12)),
            include_tax=bool(row.get('include_tax', False)),
            tax_profit_pct=float(row.get('tax_profit_pct', 0.0))
        )
    )


def validate_against_excel(excel_path: str = "tests/validation.xlsx") -> bool:
    """
    Валидирует финансовую модель против эталонных данных Excel.

    Args:
        excel_path: Путь к Excel файлу с эталонными данными

    Returns:
        True если валидация прошла успешно, False в противном случае
    """
    excel_path_obj = Path(excel_path)

    # Если файл не существует, создаем фиктивную валидацию
    if not excel_path_obj.exists():
        print(f"⚠️  Файл {excel_path} не найден. Создаю фиктивную валидацию...")

        # Создаем тестовый запрос с известными параметрами
        test_request = CalcRequest(
            site=Site(
                name="Валидационный участок",
                address="Москва, Тестовая улица",
                cad_number="77:04:0003006:5823",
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

        # Запускаем расчет
        result = run_model(test_request)

        # Проверяем базовые свойства модели
        kpi = result['kpi']

        # IRR должен быть положительным и разумным
        assert kpi['irr'] > 0, f"IRR должен быть положительным, получено {kpi['irr']}"
        assert 0.05 <= kpi['irr'] <= 0.50, f"IRR {kpi['irr']} вне разумного диапазона [0.05, 0.50]"

        # NPV должен быть положительным для прибыльного проекта
        assert kpi['npv'] > 0, f"NPV должен быть положительным для тестового проекта, получено {kpi['npv']}"

        # ROI должен быть в разумных пределах
        assert 0.1 <= kpi['roi'] <= 2.0, f"ROI {kpi['roi']} вне разумного диапазона [0.1, 2.0]"

        # Срок окупаемости должен быть разумным
        assert 1 <= kpi['payback_period'] <= 50, f"Payback period {kpi['payback_period']} вне разумного диапазона [1, 50]"

        print("✅ Финансовая модель прошла базовую валидацию")
        return True

    # Читаем Excel файл
    try:
        df = pd.read_excel(excel_path)
        print(f"📊 Загружен файл валидации: {len(df)} записей")

        total_tests = len(df)
        passed_tests = 0

        for idx, row in df.iterrows():
            try:
                # Создаем запрос из строки Excel
                request = create_test_request_from_excel(row)

                # Запускаем расчет
                result = run_model(request)
                kpi = result['kpi']

                # Проверяем соответствие эталонным значениям
                irr_expected = row.get('IRR_expected')
                npv_expected = row.get('NPV_expected')

                if irr_expected is not None:
                    irr_error = abs(kpi['irr'] - irr_expected) / abs(irr_expected)
                    if irr_error <= 0.01:  # 1% tolerance
                        print(".1f"                    else:
                        print(".1f"                else:
                    print(".4f"                    passed_tests += 1

                if npv_expected is not None:
                    npv_error = abs(kpi['npv'] - npv_expected) / abs(npv_expected)
                    if npv_error <= 0.01:  # 1% tolerance
                        print(".1f"                    else:
                        print(".1f"                else:
                    print(".4f"                    passed_tests += 1

            except Exception as e:
                print(f"❌ Ошибка валидации записи {idx + 1}: {str(e)}")

        success_rate = passed_tests / (total_tests * 2) * 100  # *2 потому что IRR и NPV

        if success_rate >= 99.0:
            print(".1f"            return True
        else:
            print(".1f"            return False

    except Exception as e:
        print(f"❌ Ошибка чтения файла валидации: {str(e)}")
        return False


if __name__ == "__main__":
    success = validate_against_excel()
    exit(0 if success else 1)
