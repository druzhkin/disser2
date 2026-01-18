"""Автоматическая проверка KPI и генерация предупреждений."""

from typing import Dict, List, Any


def check_kpi(kpi: Dict[str, Any], irr_floor: float = 0.12) -> List[str]:
    """
    Проверяет финансовые показатели и генерирует предупреждения.

    Args:
        kpi: Словарь с финансовыми показателями
        irr_floor: Минимальный целевой IRR (по умолчанию 12%)

    Returns:
        Список текстовых предупреждений
    """
    warnings = []

    # Проверка IRR
    irr = kpi.get('irr', 0)
    if irr < irr_floor:
        warnings.append(f"IRR ниже порога {irr_floor*100:.0f}%: текущий {irr*100:.1f}%")
    elif irr < irr_floor * 1.1:  # Предупреждение при приближении к порогу
        warnings.append(f"IRR близок к порогу: {irr*100:.1f}% (порог {irr_floor*100:.0f}%)")

    # Проверка NPV
    npv = kpi.get('npv', 0)
    if npv < 0:
        warnings.append(f"NPV отрицательный: {npv:,.0f} ₽ - проект убыточный")
    elif npv < 10000000:  # Менее 10 млн руб
        warnings.append(f"NPV низкий: {npv:,.0f} ₽ - рассмотрите оптимизацию")

    # Проверка ROI
    roi = kpi.get('roi', 0)
    if roi < 0.2:
        warnings.append(f"ROI ниже 20%: {roi*100:.1f}% - низкая доходность")
    elif roi > 3.0:  # Слишком высокая доходность может указывать на ошибки
        warnings.append(f"ROI очень высокий: {roi*100:.1f}% - проверьте корректность данных")

    # Проверка срока окупаемости
    payback = kpi.get('payback_period', 0)
    if payback > 15:  # Более 15 кварталов (3.75 лет)
        warnings.append(f"Длительный срок окупаемости: {payback} кварталов")
    elif payback > 12:  # Более 12 кварталов (3 лет)
        warnings.append(f"Срок окупаемости выше среднего: {payback} кварталов")

    # Проверка соотношения CAPEX к общему доходу
    capex_total = kpi.get('capex_total', 0)
    revenue_total = kpi.get('revenue_total', 0)
    if revenue_total > 0:
        capex_ratio = capex_total / revenue_total
        if capex_ratio > 0.8:
            warnings.append(f"Высокие капитальные затраты: {capex_ratio*100:.1f}% от выручки")
        elif capex_ratio < 0.2:
            warnings.append(f"Низкие капитальные затраты: {capex_ratio*100:.1f}% от выручки - возможно неполные данные")

    return warnings


def check_infrastructure(deficits: Dict[str, float]) -> List[str]:
    """
    Проверяет инфраструктурные дефициты и генерирует рекомендации.

    Args:
        deficits: Словарь дефицитов инфраструктуры (тип -> значение 0-1)

    Returns:
        Список рекомендаций по инфраструктуре
    """
    recommendations = []

    # Критические дефициты (высокий приоритет)
    critical_threshold = 0.7
    high_threshold = 0.5

    critical_deficits = [
        (infra_type, deficit) for infra_type, deficit in deficits.items()
        if deficit >= critical_threshold
    ]

    high_deficits = [
        (infra_type, deficit) for infra_type, deficit in deficits.items()
        if high_threshold <= deficit < critical_threshold
    ]

    # Рекомендации для критических дефицитов
    for infra_type, deficit in critical_deficits:
        type_name = _get_infrastructure_name(infra_type)
        recommendations.append(
            f"Критический дефицит {type_name}: {deficit*100:.0f}% - "
            "необходимо срочное развитие инфраструктуры"
        )

    # Рекомендации для высоких дефицитов
    for infra_type, deficit in high_deficits:
        type_name = _get_infrastructure_name(infra_type)
        recommendations.append(
            f"Высокий дефицит {type_name}: {deficit*100:.0f}% - "
            "рекомендуется увеличить площади"
        )

    # Общая оценка инфраструктурной обеспеченности
    avg_deficit = sum(deficits.values()) / len(deficits) if deficits else 0

    if avg_deficit >= 0.6:
        recommendations.append(
            f"Общий уровень инфраструктурной обеспеченности низкий: {avg_deficit*100:.0f}% - "
            "комплексное развитие социальной инфраструктуры"
        )
    elif avg_deficit >= 0.4:
        recommendations.append(
            f"Средний уровень инфраструктурной обеспеченности: {avg_deficit*100:.0f}% - "
            "требуется точечное развитие"
        )

    return recommendations


def check_site_attractiveness(site_index: float, deficits: Dict[str, float]) -> List[str]:
    """
    Проверяет индекс привлекательности участка и дает рекомендации.

    Args:
        site_index: Индекс привлекательности участка (0-1)
        deficits: Словарь дефицитов инфраструктуры

    Returns:
        Список рекомендаций по участку
    """
    recommendations = []

    if site_index < 0.3:
        recommendations.append(
            f"Низкий индекс привлекательности участка: {site_index*100:.1f}% - "
            "рассмотреть альтернативные локации"
        )
    elif site_index < 0.5:
        recommendations.append(
            f"Средний индекс привлекательности участка: {site_index*100:.1f}% - "
            "возможна оптимизация инфраструктуры"
        )
    elif site_index >= 0.8:
        recommendations.append(
            f"Высокий индекс привлекательности участка: {site_index*100:.1f}% - "
            "отличный выбор локации"
        )

    # Анализ влияния разных факторов
    loc_score = 1.0  # Фиктивное значение для локации
    attr_score = 1.0 - (sum(deficits.values()) / len(deficits)) if deficits else 0.5
    norm_score = 1.0 - deficits.get('school', 0.5)

    if attr_score < 0.5:
        recommendations.append(
            "Аттрактивность окружения снижена из-за инфраструктурных дефицитов - "
            "требуется развитие социальной инфраструктуры"
        )

    if norm_score < 0.5:
        recommendations.append(
            "Нормативная обеспеченность низкая - приоритетное развитие образовательной инфраструктуры"
        )

    return recommendations


def _get_infrastructure_name(infra_type: str) -> str:
    """Возвращает человеко-читаемое название типа инфраструктуры."""
    names = {
        'school': 'школ',
        'kindergarten': 'детских садов',
        'clinic': 'поликлиник',
        'park': 'парков',
        'metro': 'метро',
        'sport': 'спортивных объектов',
        'retail': 'торговых площадей'
    }
    return names.get(infra_type, infra_type)


def comprehensive_check(kpi: Dict[str, Any],
                       deficits: Dict[str, float] = None,
                       site_index: float = None) -> Dict[str, List[str]]:
    """
    Комплексная проверка всех показателей проекта.

    Args:
        kpi: Финансовые показатели
        deficits: Дефициты инфраструктуры (опционально)
        site_index: Индекс привлекательности участка (опционально)

    Returns:
        Словарь с предупреждениями и рекомендациями по категориям
    """
    result = {
        'financial_warnings': check_kpi(kpi),
        'infrastructure_recommendations': check_infrastructure(deficits or {}),
        'site_recommendations': check_site_attractiveness(site_index or 0.5, deficits or {}),
    }

    return result
