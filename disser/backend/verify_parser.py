"""Проверка парсера"""
import sys
sys.path.insert(0, 'C:\\Users\\rodina-adm\\Documents\\dev\\disser2\\disser')

from backend.parsers.parse_fm import parse_fm

print("Запуск парсера...")
fm = parse_fm()

print("\n" + "=" * 80)
print("РЕЗУЛЬТАТЫ ПАРСИНГА")
print("=" * 80)

print(f"\nПериоды: {fm['timeline']['periods']}")

print(f"\nKPI:")
print(f"  Net Profit: {fm['kpi']['net_profit']:,.0f} = {fm['kpi']['net_profit']/1e9:.3f} млрд")
print(f"  NPV:        {fm['kpi']['npv']:,.0f} = {fm['kpi']['npv']/1e9:.3f} млрд")
print(f"  IRR:        {fm['kpi']['irr']*100:.4f}%")
print(f"  LLCR:       {fm['kpi']['llcr']:.4f}")

print(f"\nФинансовые потоки:")
print(f"  Revenue: {fm['revenue']['total']:,.0f} = {fm['revenue']['total']/1e9:.3f} млрд")
print(f"  CAPEX:   {fm['capex']['total']:,.0f} = {fm['capex']['total']/1e9:.3f} млрд")

print("\n" + "=" * 80)
print("ПРОВЕРКА")
print("=" * 80)

ok = True

# Net Profit: должен быть 5.871 млрд
if abs(fm['kpi']['net_profit'] - 5871157253) > 1000:
    print(f"❌ Net Profit неправильный: {fm['kpi']['net_profit']}")
    ok = False
else:
    print("✓ Net Profit правильный")

# NPV: должен быть 2.746 млрд
if abs(fm['kpi']['npv'] - 2745916544) > 1000:
    print(f"❌ NPV неправильный: {fm['kpi']['npv']}")
    ok = False
else:
    print("✓ NPV правильный")

# IRR: должен быть 2.57%
if abs(fm['kpi']['irr'] - 0.0257) > 0.001:
    print(f"❌ IRR неправильный: {fm['kpi']['irr']*100}%")
    ok = False
else:
    print("✓ IRR правильный")

# LLCR: должен быть 1.20
if abs(fm['kpi']['llcr'] - 1.20) > 0.01:
    print(f"❌ LLCR неправильный: {fm['kpi']['llcr']}")
    ok = False
else:
    print("✓ LLCR правильный")

# Revenue: должен быть > 1 млрд
if fm['revenue']['total'] < 1_000_000_000:
    print(f"❌ Revenue слишком мал: {fm['revenue']['total']/1e6} млн")
    ok = False
else:
    print("✓ Revenue правильный")

# CAPEX: должен быть < -1 млрд
if fm['capex']['total'] > -1_000_000_000:
    print(f"❌ CAPEX слишком мал: {fm['capex']['total']/1e6} млн")
    ok = False
else:
    print("✓ CAPEX правильный")

if ok:
    print("\n✅ ВСЕ ПРОВЕРКИ ПРОШЛИ!")
else:
    print("\n❌ ЕСТЬ ОШИБКИ!")

