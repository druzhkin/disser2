"""
Тестовый скрипт для проверки нормативов
Кейс: 10 га × 9500 м²/га
"""

from core.norms import calculate_base_tep, InfrastructureNorms, BuildingNorms

# Входные данные
land_area_ga = 10.0
density_m2_per_ga = 9500.0

# Расчёт
norms = InfrastructureNorms()
building_norms = BuildingNorms()
tep = calculate_base_tep(land_area_ga, density_m2_per_ga, norms, building_norms)

print("="*80)
print(f"ТЕСТ НОРМАТИВОВ: {land_area_ga} га × {density_m2_per_ga} м²/га")
print("="*80)
print()

print(f"GFA: {tep['gfa_total']:,.0f} м²")
print(f"Жильё: {tep['residential_area']:,.0f} м² ({tep['residential_area']/tep['gfa_total']*100:.1f}%)")
print(f"Коммерция: {tep['commercial_area']:,.0f} м² ({tep['commercial_area']/tep['gfa_total']*100:.1f}%)")
print(f"Инфраструктура: {tep['infrastructure_area']:,.0f} м² ({tep['infrastructure_area']/tep['gfa_total']*100:.1f}%)")
print(f"Инфр. коэффициент: {tep['infrastructure_coefficient']:.4f}")
print(f"Население: {tep['population']:,.0f} чел")
print()

print("Детализация инфраструктуры:")
print("-"*80)

breakdown = tep['infrastructure_breakdown']

# ДОУ
dou = breakdown['preschool']
print(f"🏫 ДОУ:")
print(f"   Мест: {dou['places']:.1f} (норматив: {norms.preschool_places_per_1000} на 1000 чел)")
print(f"   Площадь: {dou['area_m2']:,.1f} м² ({norms.preschool_m2_per_place} м²/место)")
print(f"   CAPEX: {dou['capex_mln']:.2f} млн ₽ ({norms.cost_per_m2_common*1e6:,.0f} ₽/м²)")

# СОШ
school = breakdown['school']
print(f"🎓 СОШ:")
print(f"   Мест: {school['places']:.1f} (норматив: {norms.school_places_per_1000} на 1000 чел)")
print(f"   Площадь: {school['area_m2']:,.1f} м² ({norms.school_m2_per_place} м²/место)")
print(f"   CAPEX: {school['capex_mln']:.2f} млн ₽ ({norms.cost_per_m2_common*1e6:,.0f} ₽/м²)")

# Поликлиника
clinic = breakdown['clinic']
print(f"🏥 Поликлиника:")
print(f"   Посещений: {clinic['capacity']:.1f} (норматив: {norms.clinic_capacity_per_1000} на 1000 чел)")
print(f"   Площадь: {clinic['area_m2']:,.1f} м² ({norms.clinic_m2_per_visit} м²/посещение)")
print(f"   CAPEX: {clinic['capex_mln']:.2f} млн ₽ ({norms.cost_per_m2_common*1e6:,.0f} ₽/м²)")

# Спорт
sport = breakdown['sport']
print(f"⚽ Спорт:")
print(f"   Площадь: {sport['area_m2']:,.1f} м² (норматив: {norms.sport_area_m2_per_1000} на 1000 чел)")
print(f"   CAPEX: {sport['capex_mln']:.2f} млн ₽ ({norms.sport_cost_per_m2*1e6:,.0f} ₽/м²)")

# Парки
park = breakdown['park']
print(f"🌳 Парки:")
print(f"   Площадь: {park['area_m2']:,.1f} м² (норматив: {norms.park_area_m2_per_capita} м²/чел)")
print(f"   CAPEX: {park['capex_mln']:.2f} млн ₽ ({norms.park_cost_per_m2*1e6:,.0f} ₽/м²)")

# Дороги
roads = breakdown['roads']
print(f"🛣️ Дороги:")
print(f"   Площадь: {roads['area_m2']:,.1f} м² (18% от участка)")
print(f"   CAPEX: {roads['capex_mln']:.2f} млн ₽ ({norms.road_cost_per_m2*1e6:,.0f} ₽/м²)")

print()
print("="*80)
print(f"ИТОГО CAPEX инфраструктуры: {tep['infrastructure_capex_total']:,.2f} млн ₽")
print(f"                           = {tep['infrastructure_capex_total']/1000:.2f} млрд ₽")
print("="*80)
print()

# Проверка на 1000 жителей
population_k = tep['population'] / 1000
print("Проверка (на 1000 жителей):")
print(f"ДОУ: {dou['capex_mln']/population_k:.0f} млн ₽")
print(f"СОШ: {school['capex_mln']/population_k:.0f} млн ₽")
print(f"Поликлиника: {clinic['capex_mln']/population_k:.0f} млн ₽")
print(f"Спорт: {sport['capex_mln']/population_k:.3f} млн ₽")
print(f"ИТОГО (без парков/дорог): {(dou['capex_mln']+school['capex_mln']+clinic['capex_mln']+sport['capex_mln'])/population_k:.0f} млн ₽/1000 жителей")
print()
print("Ожидаемое по методике: ~1 170 млн ₽/1000 жителей")
print()

# Sanity check
total = tep['residential_area'] + tep['commercial_area'] + tep['infrastructure_area']
print(f"Sanity check: {total:,.0f} == {tep['gfa_total']:,.0f} ? {abs(total - tep['gfa_total']) < 1}")

