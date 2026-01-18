#!/usr/bin/env python3
"""
Системная проверка КРТ v2.0.

Проверяет корректность импорта всех модулей и базовую функциональность.
Используется для финальной валидации системы перед релизом.
"""

import sys
import traceback

def check_module_import(module_name: str, description: str) -> bool:
    """Проверяет импорт модуля."""
    try:
        __import__(module_name)
        print(f"✅ {description}: {module_name}")
        return True
    except ImportError as e:
        print(f"❌ {description}: {module_name} - {e}")
        return False
    except Exception as e:
        print(f"⚠️  {description}: {module_name} - Unexpected error: {e}")
        return False

def check_core_modules():
    """Проверяет импорт основных модулей."""
    print("\n🔧 Проверка импорта основных модулей:")

    modules_to_check = [
        ("fastapi", "FastAPI фреймворк"),
        ("uvicorn", "ASGI сервер"),
        ("pydantic", "Валидация данных"),
        ("numpy", "Численные расчеты"),
        ("scipy", "Научные расчеты"),
        ("pandas", "Обработка данных"),
    ]

    all_ok = True
    for module, desc in modules_to_check:
        if not check_module_import(module, desc):
            all_ok = False

    return all_ok

def check_app_modules():
    """Проверяет импорт модулей приложения."""
    print("\n🏗️  Проверка импорта модулей приложения:")

    modules_to_check = [
        ("backend.modules.optimizer.model_runner", "Финансовая модель"),
        ("app.finance.schema", "Схемы данных"),
        ("app.geo.analyzer", "Географический анализ"),
        ("app.analysis.ahp", "Метод анализа иерархий"),
        ("app.analysis.site_eval", "Оценка участка"),
        ("app.analysis.advisor", "Система рекомендаций"),
        ("app.analysis.kpi_guard", "Проверка KPI"),
        ("app.ontology.model", "Онтологическая модель"),
        ("app.finance.infra_optimizer", "Оптимизация инфраструктуры"),
    ]

    all_ok = True
    for module, desc in modules_to_check:
        if not check_module_import(module, desc):
            all_ok = False

    return all_ok

def check_api_routes():
    """Проверяет импорт API маршрутов."""
    print("\n🌐 Проверка импорта API маршрутов:")

    modules_to_check = [
        ("api.finance_routes", "Финансовые API"),
        ("api.map_routes", "Карты API"),
        ("api.ontology_routes", "Онтология API"),
        ("api.optimizer_routes", "Оптимизация API"),
    ]

    all_ok = True
    for module, desc in modules_to_check:
        if not check_module_import(module, desc):
            all_ok = False

    return all_ok

def check_basic_functionality():
    """Проверяет базовую функциональность."""
    print("\n⚙️  Проверка базовой функциональности:")

    try:
        # Проверка гео-функций
        from app.geo.analyzer import haversine_m
        distance = haversine_m(55.7558, 37.6173, 59.9343, 30.3351)
        if 630000 <= distance <= 640000:
            print("✅ Географические расчеты: Haversine корректен")
        else:
            print(f"❌ Географические расчеты: Haversine вернул {distance}, ожидается ~635000")
            return False

    except Exception as e:
        print(f"❌ Географические расчеты: {e}")
        return False

    try:
        # Проверка AHP
        from app.analysis.ahp import normalize_weights, site_score
        weights = normalize_weights({"loc": 0.4, "attr": 0.4, "norm": 0.2})
        total = sum(weights.values())
        if abs(total - 1.0) < 0.001:
            print("✅ Метод анализа иерархий: нормализация весов корректна")
        else:
            print(f"❌ Метод анализа иерархий: сумма весов = {total}, ожидается 1.0")
            return False

        score = site_score(0.8, 0.6, 0.4, weights)
        if 0 <= score <= 1:
            print("✅ Метод анализа иерархий: расчет индекса корректен")
        else:
            print(f"❌ Метод анализа иерархий: индекс = {score}, ожидается [0, 1]")
            return False

    except Exception as e:
        print(f"❌ Метод анализа иерархий: {e}")
        return False

    try:
        # Проверка финансовой схемы
        from app.finance.schema import CalcRequest, Site, Mix, Price, Cost, Calendar, Finance
        request = CalcRequest(
            site=Site(name="Test", address="Test", cad_number="123", ownership="test", area_ga=1.0),
            mix=Mix(residential_share=0.7, commercial_share=0.2, social_share=0.1,
                   sellable_ratio_res=1.0, sellable_ratio_com=0.8),
            price=Price(residential_per_m2=100000, commercial_per_m2=150000),
            cost=Cost(residential_per_m2=50000, commercial_per_m2=60000,
                     infra_lump_sum=100000000, land_lump_sum=50000000,
                     soft_cost_pct_of_hard=0.05, opex_pct_of_revenue=0.02),
            calendar=Calendar(periodicity="quarter", horizon_periods=20),
            finance=Finance(discount_rate=0.12)
        )
        print("✅ Финансовые схемы: валидация данных корректна")

    except Exception as e:
        print(f"❌ Финансовые схемы: {e}")
        return False

    try:
        # Проверка онтологии
        from app.ontology.model import OntologyNode
        node = OntologyNode(
            id="test",
            label="Тестовый узел",
            type="Участок",
            attributes={"area": 1000},
            relations=[]
        )
        print("✅ Онтологическая модель: создание узлов корректно")

    except Exception as e:
        print(f"❌ Онтологическая модель: {e}")
        return False

    return True

def main():
    """Основная функция проверки системы."""
    print("🚀 Системная проверка КРТ v2.0")
    print("=" * 50)

    all_checks_passed = True

    # Проверяем все компоненты
    checks = [
        check_core_modules,
        check_app_modules,
        check_api_routes,
        check_basic_functionality,
    ]

    for check_func in checks:
        try:
            if not check_func():
                all_checks_passed = False
        except Exception as e:
            print(f"❌ Критическая ошибка в {check_func.__name__}: {e}")
            traceback.print_exc()
            all_checks_passed = False

    print("\n" + "=" * 50)

    if all_checks_passed:
        print("✅ СИСТЕМНАЯ ПРОВЕРКА ПРОЙДЕНА")
        print("🎯 Система КРТ v2.0 готова к использованию!")
        return 0
    else:
        print("❌ СИСТЕМНАЯ ПРОВЕРКА НЕ ПРОЙДЕНА")
        print("🔧 Требуется исправление ошибок перед использованием")
        return 1

if __name__ == "__main__":
    sys.exit(main())
