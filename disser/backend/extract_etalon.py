"""Извлечение эталонных показателей из финмодели JOIS"""
import pandas as pd
import os

file_path = os.path.join(os.path.dirname(__file__), "data", "Финмодель JOIS.xlsx")

try:
    df = pd.read_excel(file_path, sheet_name="ФМ", header=None)

    # Row 186: CAPEX (расходы)
    capex_row = df.iloc[186, 1:11].tolist()
    capex_values = [float(v) if pd.notna(v) and v != '' else 0.0 for v in capex_row]
    total_capex = sum(capex_values)

    # Row 240: Revenue (доходы от продаж)
    revenue_row = df.iloc[240, 1:11].tolist()
    revenue_values = [float(v) if pd.notna(v) and v != '' else 0.0 for v in revenue_row]
    total_revenue = sum(revenue_values)

    # Чистая прибыль (Revenue - abs(CAPEX))
    net_profit = total_revenue - abs(total_capex)

    print("=" * 70)
    print("ЭТАЛОННЫЕ ДАННЫЕ ИЗ 'Финмодель JOIS.xlsx', лист 'ФМ'")
    print("=" * 70)
    print()
    print(f"Total CAPEX:    {abs(total_capex):>20,.0f} руб = {abs(total_capex)/1e6:>10,.1f} млн")
    print(f"Total Revenue:  {total_revenue:>20,.0f} руб = {total_revenue/1e6:>10,.1f} млн")
    print(f"Net Profit:     {net_profit:>20,.0f} руб = {net_profit/1e6:>10,.1f} млн")
    print()
    print("=" * 70)
    print("СРАВНЕНИЕ С ДАННЫМИ НА СКРИНШОТЕ")
    print("=" * 70)
    print()
    print("НА СКРИНШОТЕ (ДО оптимизации):")
    print(f"  CAPEX:    34,603 млн")
    print(f"  Revenue:  84,603 млн")
    print(f"  NPV:      10,700 млн")
    print()
    print("НА СКРИНШОТЕ (ПОСЛЕ оптимизации):")
    print(f"  CAPEX:    39,603 млн")
    print(f"  Revenue:  84,603 млн")
    print(f"  NPV:      19,948 млн")
    print()
    print("=" * 70)
    print("ВЫВОД:")
    print("=" * 70)

    # Сравнение
    screenshot_capex = 34603
    screenshot_revenue = 84603
    screenshot_npv = 10700

    diff_capex = abs(total_capex / 1e6 - screenshot_capex)
    diff_revenue = abs(total_revenue / 1e6 - screenshot_revenue)
    diff_npv = abs(net_profit / 1e6 - screenshot_npv)

    print()
    if diff_capex < 1000:
        print(f"✅ CAPEX совпадает (разница {diff_capex:.0f} млн)")
    else:
        print(f"❌ CAPEX НЕ совпадает! Эталон: {abs(total_capex)/1e6:.0f}, Скриншот: {screenshot_capex}")

    if diff_revenue < 1000:
        print(f"✅ Revenue совпадает (разница {diff_revenue:.0f} млн)")
    else:
        print(f"❌ Revenue НЕ совпадает! Эталон: {total_revenue/1e6:.0f}, Скриншот: {screenshot_revenue}")

    if diff_npv < 1000:
        print(f"✅ NPV совпадает (разница {diff_npv:.0f} млн)")
    else:
        print(f"❌ NPV НЕ совпадает! Эталон: {net_profit/1e6:.0f}, Скриншот: {screenshot_npv}")

    print()
    print("=" * 70)

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

