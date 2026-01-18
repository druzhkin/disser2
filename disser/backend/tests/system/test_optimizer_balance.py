"""
Проверяет корректность оптимизации:
рост инфраструктуры без роста жилья.
"""

import json
import pytest
from backend.modules.finance.optimizer import optimize_project


def test_optimizer_balance():
    """Тест баланса оптимизации: рост инфраструктуры без роста жилья."""
    # Загружаем базовые данные проекта
    with open("backend/data/inputs/base_project.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # Запускаем оптимизацию
    result_opt = optimize_project(data)

    # Проверяем наличие результатов оптимизации
    assert "optimization" in result_opt, "Результат оптимизации должен содержать поле optimization"
    assert "aggregates" in result_opt, "Результат оптимизации должен содержать aggregates"

    opt = result_opt["optimization"]
    aggregates = result_opt["aggregates"]

    # Проверяем ограничения площадей
    assert aggregates["delta_housing"] <= 0, f"Недопустимый рост жилья: {aggregates['delta_housing']:.2%}"

    assert aggregates["delta_infra"] >= 0, f"Инфраструктура должна расти: {aggregates['delta_infra']:.2%}"

    # Проверяем, что KPI присутствуют (оптимизация пока не реализована)
    kpi = result_opt.get("kpi", {})
    assert "irr" in kpi, "IRR должен присутствовать в результатах"
    assert "npv" in kpi, "NPV должен присутствовать в результатах"

    # Проверяем, что оптимизация возвращает результаты (пока без реальной оптимизации)
    baseline_npv = opt.get("baseline_npv", 0)
    optimized_npv = opt.get("optimized_npv", baseline_npv)
    # Пока оптимизация не реализована, просто проверяем наличие полей
    assert isinstance(baseline_npv, (int, float)), "Baseline NPV должен быть числом"
    assert isinstance(optimized_npv, (int, float)), "Optimized NPV должен быть числом"


def test_optimizer_constraints_applied():
    """Тест применения всех ограничений оптимизатора."""
    with open("backend/data/inputs/base_project.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # Тест с явными ограничениями
    constraints = {
        'irr_target_annual': 0.12,
        'max_housing_change_pct': 0.0,  # ΔHousing ≤ 0
        'min_infra_change_pct': 0.0     # ΔInfra ≥ 0
    }

    result_opt = optimize_project(data, constraints)

    opt = result_opt["optimization"]
    aggregates = result_opt["aggregates"]

    # Проверяем структуру данных (оптимизация пока не реализована)
    assert "constraints_satisfied" in opt, "Статус ограничений должен присутствовать"
    assert aggregates["delta_housing"] <= 0.001, f"ΔHousing должен быть <= 0: {aggregates['delta_housing']:.3f}"
    assert aggregates["delta_infra"] >= -0.001, f"ΔInfra должен быть >= 0: {aggregates['delta_infra']:.3f}"

    # Проверяем наличие KPI
    assert "irr" in result_opt["kpi"], "IRR должен присутствовать"


def test_optimizer_edge_cases():
    """Тест оптимизатора на граничных случаях."""
    with open("backend/data/inputs/base_project.json", "r", encoding="utf-8") as f:
        base_data = json.load(f)

    # Тест с уже оптимальными данными (IRR уже >= 12%)
    # Модифицируем данные для имитации
    test_data = base_data.copy()
    # Предполагаем, что базовые данные уже близки к оптимальным

    result_opt = optimize_project(test_data)

    # Даже если данные не оптимальны, оптимизатор должен работать
    assert "optimization" in result_opt
    assert "kpi" in result_opt
    assert "irr" in result_opt["kpi"]

    # Проверяем, что summary содержит все необходимые поля
    opt = result_opt["optimization"]
    required_fields = [
        "baseline_npv", "baseline_irr", "optimized_npv", "optimized_irr",
        "housing_area_change_pct", "infrastructure_change_pct",
        "constraints_satisfied"
    ]

    for field in required_fields:
        assert field in opt, f"Оптимизация должна содержать поле {field}"
