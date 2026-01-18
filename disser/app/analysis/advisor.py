"""Генерация рекомендаций на основе результатов расчетов."""

from typing import List, Dict, Any


def generate_recommendations(kpi: Dict[str, Any], deficits: Dict[str, float], irr_floor: float = 0.12) -> List[str]:
    """Генерирует рекомендации на основе KPI и инфраструктурных дефицитов.

    Args:
        kpi: Словарь с финансовыми показателями (npv, irr, payback, roi, etc.)
        deficits: Словарь дефицитов инфраструктуры (school: 0.3, clinic: 0.7, etc.)
        irr_floor: Минимальный целевой IRR (по умолчанию 12%)

    Returns:
        Список текстовых рекомендаций
    """
    recommendations = []

    # Финансовые рекомендации
    if kpi.get('irr', 0) < irr_floor:
        recommendations.append(f"IRR ниже порога ({(irr_floor * 100):.0f}%): рассмотрите повышение цен реализации или оптимизацию сроков продаж.")

    if kpi.get('npv', 0) < 0:
        recommendations.append("NPV отрицательный: пересмотрите капитальные затраты или график реализации.")

    if kpi.get('payback_period', 0) > 10:  # Для кварталов
        recommendations.append("Длительный срок окупаемости: оптимизируйте структуру доходов или сократите начальные инвестиции.")

    # Рекомендации по инфраструктуре
    for infra_type, deficit in deficits.items():
        if deficit > 0.5:  # Высокий дефицит
            type_name = {
                'school': 'школы',
                'kindergarten': 'детских садов',
                'clinic': 'поликлиник',
                'park': 'парков',
                'metro': 'метро',
                'sport': 'спортивных объектов',
                'retail': 'торговых площадей'
            }.get(infra_type, infra_type)

            recommendations.append(f"Высокий дефицит {type_name} ({(deficit * 100):.0f}%): рассмотрите увеличение площадей соответствующей инфраструктуры.")

    # Рекомендации по социальным аспектам
    if deficits.get('school', 0) > 0.3 or deficits.get('kindergarten', 0) > 0.3:
        recommendations.append("Образовательная инфраструктура перегружена: приоритетное развитие детских учреждений.")

    if deficits.get('clinic', 0) > 0.4:
        recommendations.append("Недостаточно медицинской инфраструктуры: увеличьте площади поликлиник и медицинских центров.")

    # Общие рекомендации
    total_deficit = sum(deficits.values()) / len(deficits) if deficits else 0
    if total_deficit > 0.4:
        recommendations.append("Общий уровень инфраструктурного обеспечения низкий: комплексное развитие социальной инфраструктуры.")

    # Рекомендации по оптимизации
    if kpi.get('roi', 0) < 0.3:
        recommendations.append("Низкая доходность: рассмотрите диверсификацию источников дохода или повышение качества проекта.")

    return recommendations
