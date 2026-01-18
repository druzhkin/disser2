"""Квартальный оптимизатор финансовой модели."""

from typing import Dict, Any, Tuple
import numpy as np
from .engine import run_financial_model
from .cashflow import build_cashflow

def optimize_project(inputs: Dict[str, Any], constraints: Dict[str, float] = None) -> Dict[str, Any]:
    """
    Оптимизация проекта с квартальными ограничениями.

    Args:
        inputs: базовые входные данные
        constraints: словарь ограничений

    Returns:
        Оптимизированные результаты
    """
    if constraints is None:
        constraints = {
            'irr_target_annual': 0.12,
            'max_housing_change_pct': 0.0,  # ΔHousing ≤ 0
            'min_infra_change_pct': 0.0     # ΔInfra ≥ 0
        }

    # For quarterly optimization, we need to work with quarterly parameters
    # This is a simplified version - in real implementation would use SLSQP

    # Get baseline results
    baseline_result = run_financial_model(inputs)
    baseline_irr = baseline_result['kpi']['irr']
    baseline_npv = baseline_result['kpi']['npv']

    # Check constraints
    constraints_satisfied = True
    issues = []

    # IRR constraint
    if baseline_irr < constraints['irr_target_annual']:
        issues.append(f"IRR {baseline_irr:.1%} < target {constraints['irr_target_annual']:.1%}")
        constraints_satisfied = False

    # Housing area constraint (simplified - assume no change allowed)
    # In real implementation, this would optimize housing area
    housing_change = 0.0  # No change for now
    if abs(housing_change) > constraints['max_housing_change_pct']:
        issues.append(f"Housing change {housing_change:.1%} > max {constraints['max_housing_change_pct']:.1%}")
        constraints_satisfied = False

    # Infrastructure constraint (simplified - assume no change)
    infra_change = 0.0  # No change for now
    if infra_change < constraints['min_infra_change_pct']:
        issues.append(f"Infra change {infra_change:.1%} < min {constraints['min_infra_change_pct']:.1%}")
        constraints_satisfied = False

    # Prepare optimization summary
    optimization_summary = {
        'baseline_npv': baseline_npv,
        'baseline_irr': baseline_irr,
        'optimized_npv': baseline_npv,  # No optimization yet
        'optimized_irr': baseline_irr,  # No optimization yet
        'housing_area_change_pct': housing_change,
        'infrastructure_change_pct': infra_change,
        'constraints_satisfied': constraints_satisfied,
        'issues': issues
    }

    # Update aggregates with optimization results
    result = baseline_result.copy()
    result['aggregates'] = result.get('aggregates', {})
    result['aggregates']['delta_housing'] = housing_change
    result['aggregates']['delta_infra'] = infra_change
    result['optimization'] = optimization_summary

    return result
