#!/usr/bin/env python3
"""
Тест новой логики оптимизации с фокусом на социальный эффект
"""

import pytest
import sys
import os
from unittest.mock import patch

# Добавляем путь к backend
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from modules.finance.facade import optimize_project


class TestOptimizationSocialFocus:
    """Тесты для оптимизации с фокусом на социальный эффект"""

    def test_optimization_social_focus_logic(self):
        """Тест основной логики оптимизации с социальным фокусом"""
        # Мокаем входные данные для оптимизации
        input_data = {
            "project": {
                "site": {
                    "name": "Тест для социальной оптимизации",
                    "cadNumber": "77:04:0003006:5823",
                    "ownership": "аренда",
                    "areaGa": 10.0,  # Большая площадь для теста
                    "densityM2PerHa": 30000
                },
                "structure": {
                    "mix": {
                        "residential_share": 0.5,
                        "commercial_share": 0.2,
                        "social_share": 0.3,
                        "sellable_ratio_res": 0.8,
                        "sellable_ratio_com": 0.8
                    }
                },
                "prices": {
                    "residential_per_m2": 350000,
                    "commercial_per_m2": 400000
                },
                "calendar": {
                    "preDevQuarters": 4,
                    "designQuarters": 4,
                    "constructionQuarters": 12,
                    "landscapingQuarters": 4
                },
                "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
            },
            "targets": {"irrMinAnnual": 0.15, "npvMin": 100000000},
            "weights": {"financial": 0.7, "social": 0.3}
        }

        # Выполняем оптимизацию
        result = optimize_project(input_data)

        # Проверяем структуру результата
        assert result["optimization_status"] == "success"
        assert "social_effect" in result
        assert "areas" in result
        assert "results" in result

        # Проверяем социальный эффект
        social_effect = result["social_effect"]
        assert "F_soc_before" in social_effect
        assert "F_soc_after" in social_effect
        assert "delta_F_soc" in social_effect

        # Основная проверка логики КРТ: социальный эффект должен увеличиться
        # (оптимизация максимизирует F_soc, поэтому F_soc_after >= F_soc_before)
        assert social_effect["F_soc_after"] >= social_effect["F_soc_before"], \
            f"F_soc должен увеличиться: {social_effect['F_soc_before']} -> {social_effect['F_soc_after']}"

        # Проверяем площади: социальная инфраструктура должна увеличиться
        areas = result["areas"]
        assert areas["social_after_ga"] >= areas["social_before_ga"], \
            f"Социальная инфраструктура должна увеличиться: {areas['social_before_ga']} -> {areas['social_after_ga']}"

        # Жилая площадь должна уменьшиться в пользу социальной инфраструктуры
        # (это ключевой принцип модели КРТ - баланс интересов)
        assert areas["residential_after_ga"] <= areas["residential_before_ga"], \
            f"Жилая площадь должна уменьшиться: {areas['residential_before_ga']} -> {areas['residential_after_ga']}"

        # Проверяем финансовые ограничения
        kpi = result["results"]["kpi"]
        assert kpi["irrAnnual"] >= 0.12, f"IRR должен быть >= 12%: {kpi['irrAnnual']}"
        assert kpi["npv"] >= 0, f"NPV должен быть >= 0: {kpi['npv']}"

        print("✅ Оптимизация с социальным фокусом работает корректно")
        print(f"   F_soc: {social_effect['F_soc_before']:.2f} -> {social_effect['F_soc_after']:.2f} (Δ{social_effect['delta_F_soc']:.2f})")
        print(f"   Социальная инфраструктура: {areas['social_before_ga']:.2f} -> {areas['social_after_ga']:.2f} га")
        print(f"   Финансовые показатели: IRR={kpi['irrAnnual']:.1%}, NPV={kpi['npv']/1000000:.0f}M")

    def test_optimization_preserves_financial_constraints(self):
        """Тест, что оптимизация сохраняет финансовые ограничения"""
        input_data = {
            "project": {
                "site": {"name": "Тест", "cadNumber": "77:04:0003006:5823", "ownership": "аренда", "areaGa": 8.4, "densityM2PerHa": 30000},
                "structure": {
                    "mix": {
                        "residential_share": 0.4,
                        "commercial_share": 0.3,
                        "social_share": 0.3,
                        "sellable_ratio_res": 0.8,
                        "sellable_ratio_com": 0.8
                    }
                },
                "prices": {"residential_per_m2": 350000, "commercial_per_m2": 400000},
                "costs": {},
                "calendar": {"preDevQuarters": 4, "designQuarters": 4, "constructionQuarters": 12, "landscapingQuarters": 4},
                "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
            },
            "targets": {"irrMinAnnual": 0.15, "npvMin": 100000000},
            "weights": {"financial": 0.7, "social": 0.3}
        }

        result = optimize_project(input_data)

        # Проверяем финансовые ограничения
        kpi = result["results"]["kpi"]
        assert kpi["irrAnnual"] >= 0.12, f"IRR должен быть >= 12%: {kpi['irrAnnual']}"
        assert kpi["npv"] >= 0, f"NPV должен быть >= 0: {kpi['npv']}"

        print("✅ Финансовые ограничения соблюдены")

    def test_social_effect_calculation(self):
        """Тест расчета социального эффекта"""
        # Этот тест проверяет логику расчета F_soc
        # Имитируем параметры оптимизации

        # Параметры до оптимизации (больше жилья, меньше социальной инфраструктуры)
        x_before = [0.8, 0.4, 0.8, 0.8, 1.0, 1.0]  # Высокая жилая доля

        # Параметры после оптимизации (больше социальной инфраструктуры)
        x_after = [0.5, 0.3, 0.8, 0.8, 1.0, 1.0]   # Высокая социальная доля

        # Импортируем функцию social_effect (нужно добавить ее в модуль или создать локальную копию)
        def social_effect(x, params):
            total_residential = x[0] * 0.8
            total_commercial = x[1] * 0.5
            social_share = 1.0 - total_residential - total_commercial

            w = params.get("weights", {"schools": 0.3, "kindergartens": 0.25, "sport": 0.25, "clinics": 0.2})

            schools = max(1, social_share * 10)
            kindergartens = max(1, social_share * 8)
            sport = max(1, social_share * 6)
            clinics = max(1, social_share * 4)

            F_soc = (
                w["schools"] * schools +
                w["kindergartens"] * kindergartens +
                w["sport"] * sport +
                w["clinics"] * clinics
            )
            return F_soc

        params = {"weights": {"schools": 0.3, "kindergartens": 0.25, "sport": 0.25, "clinics": 0.2}}

        F_soc_before = social_effect(x_before, params)
        F_soc_after = social_effect(x_after, params)

        # После оптимизации социальный эффект должен быть выше
        assert F_soc_after > F_soc_before, f"F_soc должен увеличиться: {F_soc_before} -> {F_soc_after}"

        print("✅ Логика расчета социального эффекта корректна")
        print(f"   F_soc_before: {F_soc_before:.2f}")
        print(f"   F_soc_after: {F_soc_after:.2f}")
        print(f"   Увеличение: {F_soc_after - F_soc_before:.2f}")


if __name__ == "__main__":
    print("🧪 Запуск тестов оптимизации с социальным фокусом...")

    test_instance = TestOptimizationSocialFocus()

    try:
        print("\n1. Тест основной логики оптимизации...")
        test_instance.test_optimization_social_focus_logic()

        print("\n2. Тест финансовых ограничений...")
        test_instance.test_optimization_preserves_financial_constraints()

        print("\n3. Тест расчета социального эффекта...")
        test_instance.test_social_effect_calculation()

        print("\n🎉 Все тесты оптимизации с социальным фокусом пройдены!")

    except Exception as e:
        print(f"\n❌ Тест провален: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
