"""Ручная проверка парсера"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from parsers.parse_fm import parse_fm

print("=" * 100)
print("ПРОВЕРКА ПАРСЕРА ФИНМОДЕЛИ")
print("=" * 100)

try:
    fm = parse_fm()

    print("\n✓ Парсер отработал без ошибок")

    print("\n" + "=" * 100)
    print("TIMELINE")
    print("=" * 100)
    print(f"Периоды: {fm['timeline']['periods']}")
    print(f"Начало: {fm['timeline']['start_date']}")
    print(f"Конец: {fm['timeline']['end_date']}")

    print("\n" + "=" * 100)
    print("KPI")
    print("=" * 100)
    print(f"Net Profit: {fm['kpi']['net_profit']:,.0f} руб = {fm['kpi']['net_profit']/1e9:.3f} млрд ₽")
    print(f"NPV:        {fm['kpi']['npv']:,.0f} руб = {fm['kpi']['npv']/1e9:.3f} млрд ₽")
    print(f"IRR:        {fm['kpi']['irr']*100:.4f}%")
    print(f"LLCR:       {fm['kpi']['llcr']:.4f}")

    print("\n" + "=" * 100)
    print("ФИНАНСОВЫЕ ПОТОКИ")
    print("=" * 100)
    print(f"Revenue (итого): {fm['revenue']['total']:,.0f} руб = {fm['revenue']['total']/1e9:.3f} млрд ₽")
    print(f"CAPEX (итого):   {fm['capex']['total']:,.0f} руб = {fm['capex']['total']/1e9:.3f} млрд ₽")

    print(f"\nRevenue по периодам (первые 10): {[f'{v/1e6:.1f}M' for v in fm['revenue']['by_period'][:10]]}")
    print(f"CAPEX по периодам (первые 10):   {[f'{v/1e6:.1f}M' for v in fm['capex']['by_period'][:10]]}")

    print("\n" + "=" * 100)
    print("ПРОВЕРКА ПРАВИЛЬНОСТИ")
    print("=" * 100)

    # Проверка против данных из скриншота
    expected = {
        'net_profit': 5871157253,
        'npv': 2745916544,
        'irr': 0.0257,
        'llcr': 1.20
    }

    errors = []

    # Net Profit
    diff = abs(fm['kpi']['net_profit'] - expected['net_profit'])
    if diff > 1000:
        errors.append(f"Net Profit: ожидалось {expected['net_profit']:,.0f}, получено {fm['kpi']['net_profit']:,.0f}")
    else:
        print("✓ Net Profit правильный (5.871 млрд)")

    # NPV
    diff = abs(fm['kpi']['npv'] - expected['npv'])
    if diff > 1000:
        errors.append(f"NPV: ожидалось {expected['npv']:,.0f}, получено {fm['kpi']['npv']:,.0f}")
    else:
        print("✓ NPV правильный (2.746 млрд)")

    # IRR
    diff = abs(fm['kpi']['irr'] - expected['irr'])
    if diff > 0.001:
        errors.append(f"IRR: ожидалось {expected['irr']*100:.2f}%, получено {fm['kpi']['irr']*100:.2f}%")
    else:
        print("✓ IRR правильный (2.57%)")

    # LLCR
    diff = abs(fm['kpi']['llcr'] - expected['llcr'])
    if diff > 0.01:
        errors.append(f"LLCR: ожидалось {expected['llcr']:.2f}, получено {fm['kpi']['llcr']:.2f}")
    else:
        print("✓ LLCR правильный (1.20)")

    # Revenue должен быть > 1 млрд
    if fm['revenue']['total'] < 1_000_000_000:
        errors.append(f"Revenue слишком мал: {fm['revenue']['total']/1e6:.1f} млн (должен быть > 1 млрд)")
    else:
        print(f"✓ Revenue правильный ({fm['revenue']['total']/1e9:.3f} млрд)")

    # CAPEX должен быть < -1 млрд
    if fm['capex']['total'] > -1_000_000_000:
        errors.append(f"CAPEX слишком мал: {fm['capex']['total']/1e6:.1f} млн (должен быть < -1 млрд)")
    else:
        print(f"✓ CAPEX правильный ({fm['capex']['total']/1e9:.3f} млрд)")

    if errors:
        print("\n" + "=" * 100)
        print("❌ ОШИБКИ:")
        print("=" * 100)
        for err in errors:
            print(f"  - {err}")
    else:
        print("\n" + "=" * 100)
        print("✅ ВСЕ ПРОВЕРКИ ПРОШЛИ!")
        print("=" * 100)

except Exception as e:
    print(f"\n❌ ОШИБКА: {e}")
    import traceback
    traceback.print_exc()

