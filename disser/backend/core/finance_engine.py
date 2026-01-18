from .norms import calculate_base_tep, apply_optimization_delta, InfrastructureNorms, BuildingNorms
import numpy as np
from scipy.optimize import brentq
from datetime import datetime
import json
import os


def calculate_npv(cashflows: list, discount_rate_quarterly: float) -> float:
    """
    Расчёт NPV (чистой приведённой стоимости) из денежных потоков
    
    Args:
        cashflows: Список денежных потоков по периодам
        discount_rate_quarterly: Квартальная ставка дисконтирования
    
    Returns:
        NPV в рублях
    """
    npv = 0.0
    for t, cf in enumerate(cashflows):
        npv += cf / ((1 + discount_rate_quarterly) ** t)
    return npv


def calculate_irr(cashflows: list) -> float:
    """
    Расчёт IRR (внутренней нормы доходности) численным методом
    IRR - это ставка, при которой NPV = 0
    
    Args:
        cashflows: Список денежных потоков по периодам
    
    Returns:
        IRR (квартальная ставка)
    """
    try:
        # Используем метод Брента для поиска корня NPV=0
        irr_quarterly = brentq(
            lambda r: calculate_npv(cashflows, r),
            -0.99,  # минимальная ставка
            10.0,   # максимальная ставка
            maxiter=1000
        )
        # Переводим в годовую: (1 + r_q)^4 - 1
        irr_annual = (1 + irr_quarterly) ** 4 - 1
        return irr_annual
    except (ValueError, RuntimeError):
        # Если не удалось найти IRR (например, все потоки отрицательные)
        return 0.0


def build_cashflows(
    revenue: float,
    capex_hard: float,
    capex_soft: float,
    capex_land: float,
    capex_infra: float,
    quarters: int
) -> list:
    """
    Построение денежных потоков проекта (ИСПРАВЛЕНО по эталонной Excel-модели)
    
    График (строгое соответствие Excel):
    - Q0: Земля + ВСЯ инфраструктура (начальные инвестиции)
    - Q1-Q2: Предпроектная подготовка (5% hard + 100% soft)
    - Q3-Q4: Проектирование (5% hard)
    - Q5-Q12: Строительство (90% hard, 8 кварталов равномерно)
    - Q13-Q18: Продажи (выручка равномерно по 6 кварталам)
    
    Args:
        revenue: Общая выручка (₽)
        capex_hard: Hard cost строительства (млн ₽)
        capex_soft: Soft cost (млн ₽)
        capex_land: Стоимость земли (млн ₽)
        capex_infra: CAPEX инфраструктуры (млн ₽)
        quarters: Горизонт расчёта (кварталов, обычно 18)
    
    Returns:
        Список денежных потоков по кварталам [Q0..Q17] (18 элементов)
    """
    cashflows = [0.0] * quarters
    
    # Конвертируем млн ₽ в ₽
    capex_hard_rub = capex_hard * 1_000_000
    capex_soft_rub = capex_soft * 1_000_000
    capex_land_rub = capex_land * 1_000_000
    capex_infra_rub = capex_infra * 1_000_000
    
    # Q0: Начальные инвестиции (Земля + ВСЯ инфраструктура)
    if quarters > 0:
        cashflows[0] = -(capex_land_rub + capex_infra_rub)
    
    # Q1-Q2: Предпроектная подготовка (5% hard + 100% soft)
    # Уменьшено с 10% до 5% по Excel-модели
    predev_cost = capex_hard_rub * 0.05 + capex_soft_rub
    if quarters > 1:
        cashflows[1] = -predev_cost / 2
    if quarters > 2:
        cashflows[2] = -predev_cost / 2
    
    # Q3-Q4: Проектирование (5% hard)
    # Уменьшено с 10% до 5% по Excel-модели
    design_cost = capex_hard_rub * 0.05
    if quarters > 3:
        cashflows[3] = -design_cost / 2
    if quarters > 4:
        cashflows[4] = -design_cost / 2
    
    # Q5-Q12: Строительство (90% hard, без инфры - она уже в Q0)
    # Увеличено с 80% до 90% = 100% - 5% (пред) - 5% (проект)
    construction_cost = capex_hard_rub * 0.90
    construction_quarters = min(8, quarters - 4)
    for q in range(5, 5 + construction_quarters):
        if q < quarters:
            cashflows[q] = -construction_cost / construction_quarters
    
    # Q13-Q18: Продажи (равномерно по 6 кварталам)
    # ИСПРАВЛЕНО: используем ФАКТИЧЕСКОЕ количество оставшихся периодов
    # В массиве cashflows индексы 0..17 (18 элементов)
    # Q13 в Excel = индекс 12 в массиве (или Q13 = индекс 13, если считаем Q0=0, Q1=1...)
    # Но для 18-квартального горизонта:
    # - Q0 (начало) = индекс 0
    # - Q12 (конец стройки) = индекс 12
    # - Q13-Q18 (продажи) = индексы 12-17 (6 кварталов)
    sales_start = 12  # ИСПРАВЛЕНО: Q13 в нумерации Excel = индекс 12 в массиве (0-based)
    if quarters > sales_start:
        # Количество кварталов продаж = от sales_start до конца
        sales_periods = list(range(sales_start, quarters))
        sales_quarters_count = len(sales_periods)
        
        if sales_quarters_count > 0:
            revenue_per_quarter = revenue / sales_quarters_count
            for q in sales_periods:
                cashflows[q] = revenue_per_quarter
    
    return cashflows


def _get_period_label(period: int) -> str:
    """
    Возвращает читаемое название для периода
    
    Маппинг (0-based индексы → Excel-нумерация):
    - Индекс 0 = Q0 (начальные инвестиции)
    - Индексы 1-2 = Q1-Q2 (предпроект)
    - Индексы 3-4 = Q3-Q4 (проектирование)
    - Индексы 5-11 = Q5-Q11 (строительство)
    - Индексы 12-17 = Q12-Q17 (продажи), в Excel это Q13-Q18
    """
    if period == 0:
        return "Q0: Начальные инвестиции (земля + инфра)"
    elif 1 <= period <= 2:
        return f"Q{period}: Предпроект"
    elif 3 <= period <= 4:
        return f"Q{period}: Проектирование"
    elif 5 <= period <= 11:
        return f"Q{period}: Строительство"
    else:
        # period >= 12 → продажи
        # В Excel это Q13-Q18, но в массиве индексы 12-17
        return f"Q{period}: Продажи"


def build_cashflow_table(
    revenue: float,
    capex_hard: float,
    capex_soft: float,
    capex_land: float,
    capex_infra: float,
    quarters: int,
    discount_rate_quarterly: float
) -> list:
    """
    Построение детальной таблицы денежных потоков для сверки с Excel
    
    Возвращает список словарей с полной информацией по каждому периоду:
    - period: номер квартала
    - label: описание фазы
    - capex_land, capex_hard, capex_soft, capex_infra: затраты по категориям (₽)
    - revenue: выручка (₽)
    - net_cashflow: чистый поток (₽)
    - discount_factor: коэффициент дисконтирования
    - discounted_cf: дисконтированный поток (₽)
    - cum_cashflow: накопленный поток (₽)
    - cum_npv: накопленный NPV (₽)
    
    Args:
        revenue: Общая выручка (₽)
        capex_hard: Hard cost (млн ₽)
        capex_soft: Soft cost (млн ₽)
        capex_land: Земля (млн ₽)
        capex_infra: Инфраструктура (млн ₽)
        quarters: Горизонт расчёта
        discount_rate_quarterly: Квартальная ставка дисконтирования
    
    Returns:
        Список словарей (таблица для Excel)
    """
    # Конвертируем млн ₽ в ₽
    capex_hard_rub = capex_hard * 1_000_000
    capex_soft_rub = capex_soft * 1_000_000
    capex_land_rub = capex_land * 1_000_000
    capex_infra_rub = capex_infra * 1_000_000
    
    # Инициализация таблицы
    table = []
    cum_cash = 0.0
    cum_npv = 0.0
    
    # Распределение затрат по периодам (как в build_cashflows)
    predev_cost = capex_hard_rub * 0.10 + capex_soft_rub
    design_cost = capex_hard_rub * 0.10
    construction_cost = capex_hard_rub * 0.80  # Инфра теперь в Q0, не в строительстве
    construction_quarters = min(8, quarters - 4)
    sales_quarters = max(1, quarters - 12)
    
    for q in range(quarters):
        # Инициализация статей для периода
        land = 0.0
        hard = 0.0
        soft = 0.0
        infra = 0.0
        rev = 0.0
        
        # Q0: Начальные инвестиции (Земля + ВСЯ инфраструктура)
        if q == 0:
            land = -capex_land_rub
            infra = -capex_infra_rub
        
        # Q1-Q2: Предпроектная (10% hard + 100% soft)
        elif q in [1, 2]:
            hard = -(capex_hard_rub * 0.10) / 2
            soft = -capex_soft_rub / 2
        
        # Q3-Q4: Проектирование (10% hard)
        elif q in [3, 4]:
            hard = -design_cost / 2
        
        # Q5-Q12: Строительство (80% hard, без инфры - она уже в Q0)
        elif 5 <= q < 5 + construction_quarters:
            hard = -(capex_hard_rub * 0.80) / construction_quarters
        
        # Q13+: Продажи
        elif q >= 13:
            rev = revenue / sales_quarters
        
        # Чистый поток
        net_cf = land + hard + soft + infra + rev
        
        # Дисконтирование
        discount_factor = 1 / ((1 + discount_rate_quarterly) ** q) if discount_rate_quarterly > 0 else 1.0
        discounted_cf = net_cf * discount_factor
        
        # Кумулятивные
        cum_cash += net_cf
        cum_npv += discounted_cf
        
        # Добавляем строку в таблицу
        table.append({
            "period": q,
            "label": _get_period_label(q),
            "capex_land": round(land, 2),
            "capex_hard": round(hard, 2),
            "capex_soft": round(soft, 2),
            "capex_infra": round(infra, 2),
            "revenue": round(rev, 2),
            "net_cashflow": round(net_cf, 2),
            "discount_factor": round(discount_factor, 6),
            "discounted_cf": round(discounted_cf, 2),
            "cum_cashflow": round(cum_cash, 2),
            "cum_npv": round(cum_npv, 2)
        })
    
    return table


def run_financial_model(data):
    """
    Полный расчётный пайплайн:
    INPUT → ТЭП(До) → Фин(До) → Оптимизация → ТЭП(После) → Фин(После)
    """
    # Безопасное извлечение данных с дефолтами
    timeline = getattr(data, 'timeline', {})
    sales = getattr(data, 'sales', {})
    capex = getattr(data, 'capex', {})
    
    # Извлекаем входные данные (если есть)
    land_area_ga = getattr(data, 'land_area_ga', 10.0)  # по умолчанию 10 га
    density_m2_per_ga = getattr(data, 'density_m2_per_ga', 9500.0)  # по умолчанию 9500 м²/га
    
    # Step 1: Base TEP by norms (BEFORE optimization)
    norms = InfrastructureNorms()
    base_tep = calculate_base_tep(land_area_ga, density_m2_per_ga, norms)
    
    # ШАГ 2: Финансовая модель ДО оптимизации
    # Выручка = жилая площадь × цена (строгая связь!)
    avg_price_per_sqm = sales.get("avg_price_per_sqm", 320000)  # дефолт 320 тыс/м²
    revenue_before = base_tep["residential_area"] * avg_price_per_sqm
    
    # CAPEX ДО: используем ТОЛЬКО нормативные расчёты
    # capex.infra_cost_mln игнорируется - все CAPEX инфры от нормативов!
    capex_infra_before = base_tep["infrastructure_capex_total"]  # млн ₽ из нормативов
    capex_hard_before = capex.get("hard_cost_mln", 14500)
    capex_soft_before = capex.get("soft_cost_mln", 1200)
    capex_land_before = capex.get("land_cost_mln", 800)
    
    # CAPEX инфры НЕ берём из входа, только из нормативного расчёта
    total_capex_before = (capex_hard_before + capex_soft_before + capex_land_before + capex_infra_before) * 1_000_000
    
    # Расчёт NPV и IRR ДО из реальных денежных потоков
    discount_rate_annual = timeline.get("discount_rate_annual", 0.12)  # дефолт 12%
    discount_rate_quarterly = (1 + discount_rate_annual) ** 0.25 - 1
    quarters = timeline.get("horizon_quarters", 18)
    
    # Строим денежные потоки
    cashflows_before = build_cashflows(
        revenue=revenue_before,
        capex_hard=capex_hard_before,
        capex_soft=capex_soft_before,
        capex_land=capex_land_before,
        capex_infra=capex_infra_before,
        quarters=quarters
    )
    
    # NPV из дисконтированных потоков
    npv_before = calculate_npv(cashflows_before, discount_rate_quarterly)
    
    # IRR - численным методом (корень NPV=0)
    irr_before = calculate_irr(cashflows_before)
    
    # Step 3: OPTIMIZATION (from input or MAI simulation)
    # Get optimization parameters from input data
    optimization = getattr(data, 'optimization', {})
    delta_infra_pct = optimization.get("delta_infra_pct", 0.0)  # Default: no change
    delta_housing_pct = optimization.get("delta_housing_pct", 0.0)  # Default: no change
    
    # TODO: If MAI module exists, call it here:
    # delta_infra_pct, delta_housing_pct = run_mai_simulation(weights, criteria, constraints)
    
    # Step 4: TEP AFTER optimization
    optimized_tep = apply_optimization_delta(base_tep, delta_infra_pct, delta_housing_pct, norms)
    
    # ШАГ 5: Финансовая модель ПОСЛЕ оптимизации
    # Выручка = жилая площадь × цена (строгая связь!)
    revenue_after = optimized_tep["residential_area"] * avg_price_per_sqm
    
    # CAPEX ПОСЛЕ: инфраструктура пересчитана от нормативов
    capex_infra_after = optimized_tep["infrastructure_capex_total"]  # млн ₽ из нормативов
    total_capex_after = (capex_hard_before + capex_soft_before + capex_land_before + capex_infra_after) * 1_000_000
    
    # Расчёт NPV и IRR ПОСЛЕ из реальных денежных потоков
    cashflows_after = build_cashflows(
        revenue=revenue_after,
        capex_hard=capex_hard_before,  # Hard cost не меняется
        capex_soft=capex_soft_before,  # Soft cost не меняется
        capex_land=capex_land_before,  # Земля не меняется
        capex_infra=capex_infra_after,  # Инфра изменилась!
        quarters=quarters
    )
    
    # NPV из дисконтированных потоков
    npv_after = calculate_npv(cashflows_after, discount_rate_quarterly)
    
    # IRR - численным методом (корень NPV=0)
    irr_after = calculate_irr(cashflows_after)
    
    # ШАГ 6: ДЕТАЛЬНЫЕ ТАБЛИЦЫ ДЕНЕЖНЫХ ПОТОКОВ (для сверки с Excel)
    cashflow_table_before = build_cashflow_table(
        revenue=revenue_before,
        capex_hard=capex_hard_before,
        capex_soft=capex_soft_before,
        capex_land=capex_land_before,
        capex_infra=capex_infra_before,
        quarters=quarters,
        discount_rate_quarterly=discount_rate_quarterly
    )
    
    cashflow_table_after = build_cashflow_table(
        revenue=revenue_after,
        capex_hard=capex_hard_before,  # Hard cost не меняется
        capex_soft=capex_soft_before,  # Soft cost не меняется
        capex_land=capex_land_before,  # Земля не меняется
        capex_infra=capex_infra_after,
        quarters=quarters,
        discount_rate_quarterly=discount_rate_quarterly
    )
    
    # ШАГ 7: ФОРМИРОВАНИЕ ПОЛНОГО JSON ДЛЯ СВЕРКИ
    full_model_json = {
        "meta": {
            "timestamp": datetime.now().isoformat(),
            "source": "KRT Finance Engine v1.3",
            "discount_rate_annual": discount_rate_annual,
            "discount_rate_quarterly": discount_rate_quarterly,
            "currency": "RUB",
            "periods": quarters,
            "land_area_ga": land_area_ga,
            "density_m2_per_ga": density_m2_per_ga,
        },
        "cashflow_table_before": cashflow_table_before,
        "cashflow_table_after": cashflow_table_after,
        "summary_before": {
            "revenue_total": revenue_before,
            "capex_total": total_capex_before,
            "capex_hard": capex_hard_before * 1_000_000,
            "capex_soft": capex_soft_before * 1_000_000,
            "capex_land": capex_land_before * 1_000_000,
            "capex_infra": capex_infra_before * 1_000_000,
            "npv": npv_before,
            "irr": irr_before,
        },
        "summary_after": {
            "revenue_total": revenue_after,
            "capex_total": total_capex_after,
            "capex_hard": capex_hard_before * 1_000_000,
            "capex_soft": capex_soft_before * 1_000_000,
            "capex_land": capex_land_before * 1_000_000,
            "capex_infra": capex_infra_after * 1_000_000,
            "npv": npv_after,
            "irr": irr_after,
        },
        "tep_before": base_tep,
        "tep_after": optimized_tep,
    }
    
    # ШАГ 8: СОХРАНЕНИЕ JSON В ФАЙЛ
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    # Save with timestamp (history)
    json_filename_ts = f"full_model_{timestamp_str}.json"
    json_path_ts = os.path.join(reports_dir, json_filename_ts)
    with open(json_path_ts, "w", encoding="utf-8") as f:
        json.dump(full_model_json, f, ensure_ascii=False, indent=2)
    
    # Save fixed copy for validation
    json_path_fixed = os.path.join(reports_dir, "financial_model.json")
    with open(json_path_fixed, "w", encoding="utf-8") as f:
        json.dump(full_model_json, f, ensure_ascii=False, indent=2)
    
    # Full financial model saved to JSON
    
    # Возвращаем результаты ДО и ПОСЛЕ + полный JSON для экспорта
    return {
        "irr": irr_after,
        "npv": npv_after,
        "delta_infra": delta_infra_pct,
        "delta_housing": delta_housing_pct,
        # Данные ДО оптимизации
        "before": {
            "tep": base_tep,
            "revenue": revenue_before,
            "capex_total": total_capex_before,
            "capex_infra": capex_infra_before * 1_000_000,
            "npv": npv_before,
            "irr": irr_before,
        },
        # Данные ПОСЛЕ оптимизации
        "after": {
            "tep": optimized_tep,
            "revenue": revenue_after,
            "capex_total": total_capex_after,
            "capex_infra": capex_infra_after * 1_000_000,
            "npv": npv_after,
            "irr": irr_after,
        },
        # ПОЛНАЯ ФИНМОДЕЛЬ ДЛЯ ЭКСПОРТА В EXCEL
        "full_model_json": full_model_json,
    }
