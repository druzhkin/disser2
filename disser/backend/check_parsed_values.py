"""Проверка что парсер извлек"""
from backend.parsers.parse_fm import parse_fm

fm = parse_fm()

print("=" * 100)
print("ЧТО ПАРСЕР ИЗВЛЕК")
print("=" * 100)

print("\nKPI:")
print(f"  NPV: {fm['kpi']['npv']:,.0f} руб = {fm['kpi']['npv']/1e9:.2f} млрд")
print(f"  IRR: {fm['kpi']['irr']*100:.2f}%")
print(f"  Net Profit: {fm['kpi']['net_profit']:,.0f} руб = {fm['kpi']['net_profit']/1e9:.2f} млрд")
print(f"  LLCR: {fm['kpi']['llcr']:.2f}")

print("\nRevenue:")
print(f"  Total: {fm['revenue']['total']:,.0f} руб = {fm['revenue']['total']/1e6:.2f} млн")

print("\nCAPEX:")
print(f"  Total: {fm['capex']['total']:,.0f} руб = {fm['capex']['total']/1e6:.2f} млн")

print("\n" + "=" * 100)
print("ОЖИДАЕМЫЕ ЗНАЧЕНИЯ (из скриншота)")
print("=" * 100)
print("\nKPI:")
print("  NPV: 2,746 млрд ₽")
print("  IRR: 2.57%")
print("  Net Profit: 5,871 млрд ₽")
print("  LLCR: 1.20")

