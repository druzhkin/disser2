"""Проверка извлеченных данных из парсера"""
import sys
sys.path.insert(0, '.')

from backend.parsers.parse_fm import parse_fm

print("=" * 100)
print("ДАННЫЕ ИЗ ПАРСЕРА")
print("=" * 100)

fm = parse_fm()

print("\nTimeline:")
print(f"  Periods: {fm['timeline']['periods']}")

print("\nТЭП:")
print(f"  Site area: {fm['tep']['site_area_ga']} га")
print(f"  Residential: {fm['tep']['residential_area']:,.0f} кв.м")
print(f"  Commercial: {fm['tep']['commercial_area']:,.0f} кв.м")
print(f"  GFA: {fm['tep']['gfa']:,.0f} кв.м")

print("\nRevenue:")
print(f"  Total: {fm['revenue']['total']:,.0f} руб = {fm['revenue']['total']/1e9:.2f} млрд ₽")
print(f"  By period (first 5): {fm['revenue']['by_period'][:5]}")

print("\nCAPEX:")
print(f"  Total: {fm['capex']['total']:,.0f} руб = {abs(fm['capex']['total'])/1e9:.2f} млрд ₽")
print(f"  By period (first 5): {fm['capex']['by_period'][:5]}")

print("\nFinancing:")
print(f"  Loan drawdown (first 5): {fm['financing']['loan_drawdown'][:5]}")
print(f"  Interest (first 5): {fm['financing']['interest'][:5]}")

print("\nCash Flow:")
print(f"  FCF (first 5): {fm['cashflow']['free'][:5]}")
print(f"  FCF total: {sum(fm['cashflow']['free']):,.0f} руб = {sum(fm['cashflow']['free'])/1e9:.2f} млрд ₽")

print("\nKPI:")
print(f"  Total cost: {fm['kpi']['total_cost']:,.0f} руб = {abs(fm['kpi']['total_cost'])/1e9:.2f} млрд ₽")
print(f"  Net profit: {fm['kpi']['net_profit']:,.0f} руб = {fm['kpi']['net_profit']/1e9:.2f} млрд ₽")
print(f"  IRR: {fm['kpi']['irr']*100:.2f}%")
print(f"  NPV: {fm['kpi']['npv']:,.0f} руб = {fm['kpi']['npv']/1e9:.2f} млрд ₽")
print(f"  Cash out: {fm['kpi']['cash_out']:,.0f} руб = {fm['kpi']['cash_out']/1e9:.2f} млрд ₽")
print(f"  LLCR: {fm['kpi']['llcr']:.2f}")

print("\n" + "=" * 100)
print("СРАВНЕНИЕ С ЭТАЛОНОМ (ИЗ СКРИНШОТА)")
print("=" * 100)

print("\nЭталонные значения из Excel:")
print("  Чистая прибыль (Row 379): 5,871 млрд ₽")
print("  NPV (Row 383): 2,746 млрд ₽")
print("  IRR (Row 380): 2.57%")
print("  LLCR (Row 399): 1.20")
print("  Себестоимость (Row 373): -29,024 млрд ₽")

print("\nПарсер извлек:")
print(f"  Чистая прибыль: {fm['kpi']['net_profit']/1e9:.2f} млрд ₽")
print(f"  NPV: {fm['kpi']['npv']/1e9:.2f} млрд ₽")
print(f"  IRR: {fm['kpi']['irr']*100:.2f}%")
print(f"  LLCR: {fm['kpi']['llcr']:.2f}")
print(f"  Total cost: {abs(fm['kpi']['total_cost'])/1e9:.2f} млрд ₽")

print("\nРАСХОЖДЕНИЯ:")
etalon_profit = 5.871e9
etalon_npv = 2.746e9
etalon_irr = 0.0257
etalon_llcr = 1.20
etalon_cost = 29.024e9

profit_diff = abs(fm['kpi']['net_profit'] - etalon_profit) / etalon_profit * 100
npv_diff = abs(fm['kpi']['npv'] - etalon_npv) / etalon_npv * 100
irr_diff = abs(fm['kpi']['irr'] - etalon_irr) / etalon_irr * 100
llcr_diff = abs(fm['kpi']['llcr'] - etalon_llcr) / etalon_llcr * 100

print(f"  Чистая прибыль: {profit_diff:.1f}% отклонение")
print(f"  NPV: {npv_diff:.1f}% отклонение")
print(f"  IRR: {irr_diff:.1f}% отклонение")
print(f"  LLCR: {llcr_diff:.1f}% отклонение")

if profit_diff < 1 and npv_diff < 1 and irr_diff < 1 and llcr_diff < 1:
    print("\n✅ ДАННЫЕ СОВПАДАЮТ С ЭТАЛОНОМ")
else:
    print("\n❌ РАСХОЖДЕНИЯ ОБНАРУЖЕНЫ")

