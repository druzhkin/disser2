"""Временный скрипт для парсинга финмодели JOIS"""
import sys
import os

# Добавляем путь к backend в PYTHONPATH
sys.path.insert(0, os.path.dirname(__file__))

from core.excel_parser import parse_financial_model_excel

# Путь к файлу
file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

try:
    data = parse_financial_model_excel(file_path, "ФМ")

    # Суммарные показатели
    total_capex = sum([cf['capex'] for cf in data['cashflow']])
    total_revenue = sum([cf['revenue'] for cf in data['cashflow']])
    net_profit = total_revenue + total_capex  # CAPEX уже отрицательный

    print("=" * 60)
    print("ЭТАЛОННЫЕ ДАННЫЕ ИЗ ФИНМОДЕЛИ JOIS")
    print("=" * 60)
    print(f"Total CAPEX:   {total_capex / 1e6:>15.1f} млн ₽")
    print(f"Total Revenue: {total_revenue / 1e6:>15.1f} млн ₽")
    print(f"Net Profit:    {net_profit / 1e6:>15.1f} млн ₽")
    print(f"Quarters:      {len(data['cashflow'])}")
    print("=" * 60)

    # Детализация по кварталам (первые 5)
    print("\nПервые 5 кварталов:")
    for cf in data['cashflow'][:5]:
        print(f"  {cf['label']:>8}: "
              f"CAPEX={cf['capex']/1e6:>8.1f}M, "
              f"Revenue={cf['revenue']/1e6:>8.1f}M, "
              f"Net={cf['net_cf']/1e6:>8.1f}M")

except Exception as e:
    print(f"Ошибка: {e}")
    import traceback
    traceback.print_exc()

