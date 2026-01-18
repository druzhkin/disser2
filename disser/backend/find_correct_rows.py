"""Script to find correct row numbers in ФМ sheet."""

import openpyxl

file_path = r"C:\Users\rodina-adm\Documents\dev\disser2\disser\backend\data\Финмодель JOIS.xlsx"

wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb["ФМ"]

print("=" * 100)
print("ПОИСК ПРАВИЛЬНЫХ СТРОК В ЛИСТЕ ФМ")
print("=" * 100)

keywords = {
    "Revenue": ["Доходы", "Revenue", "Выручка", "продаж"],
    "CAPEX": ["CAPEX", "Расходы на строительство", "Капитальные"],
    "OPEX": ["OPEX", "Операционные расходы"],
    "НДС": ["НДС", "VAT", "18%"],
    "Налог на прибыль": ["Налог на прибыль", "Profit tax"],
    "Налог на имущество": ["Налог на имущество", "Property tax"],
    "Кредит": ["Кредит", "Loan", "Заём"],
    "Проценты": ["Проценты", "Interest"],
    "Погашение": ["Погашение", "Repayment"],
    "Остаток долга": ["Остаток долга", "Loan balance"],
    "FCF": ["Free Cash Flow", "FCF"],
    "OCF": ["Operating Cash Flow", "OCF"],
    "ICF": ["Investing Cash Flow", "ICF"],
}

found_rows = {}

for row in range(1, ws.max_row + 1):
    cell_a = ws.cell(row=row, column=1)
    if cell_a.value and isinstance(cell_a.value, str):
        label = cell_a.value.lower()

        for category, search_terms in keywords.items():
            for term in search_terms:
                if term.lower() in label:
                    # Check if row has data
                    has_data = False
                    for col in range(2, min(10, ws.max_column + 1)):
                        val = ws.cell(row=row, column=col).value
                        if isinstance(val, (int, float)) and abs(val) > 0:
                            has_data = True
                            break

                    if has_data:
                        if category not in found_rows:
                            found_rows[category] = []

                        # Get values from first 5 columns
                        values = []
                        for col in range(2, min(7, ws.max_column + 1)):
                            val = ws.cell(row=row, column=col).value
                            if isinstance(val, (int, float)):
                                if abs(val) > 1000:
                                    values.append(f"{val:,.0f}")
                                else:
                                    values.append(f"{val:.2f}")
                            else:
                                values.append(str(val)[:15] if val else "")

                        found_rows[category].append({
                            "row": row,
                            "label": cell_a.value[:70],
                            "values": values
                        })
                        break

# Output results
print("\nНАЙДЕННЫЕ СТРОКИ:\n")
for category in sorted(found_rows.keys()):
    rows = found_rows[category]
    print(f"{category}:")
    for r in rows:
        print(f"  Row {r['row']:3d}: {r['label']:<60}")
        print(f"            Values: {' | '.join(r['values'][:3])}")
    print()

print("=" * 100)
print("ПРОВЕРКА KPI (Row 373-399)")
print("=" * 100 + "\n")

kpi_rows = [373, 379, 380, 381, 382, 383, 384, 386, 387, 388, 389, 390, 399]

for row in kpi_rows:
    label = ws.cell(row=row, column=1).value
    val = ws.cell(row=row, column=2).value

    if label and val is not None:
        if isinstance(val, (int, float)):
            if abs(val) > 1000000:
                val_str = f"{val / 1e9:,.3f} млрд ₽"
            elif abs(val) < 1:
                val_str = f"{val:.4f}"
            else:
                val_str = f"{val:,.2f}"
        else:
            val_str = str(val)

        print(f"Row {row:3d}: {str(label)[:60]:<60} = {val_str}")

print("\n" + "=" * 100)
print("РЕКОМЕНДУЕМЫЕ СТРОКИ ДЛЯ ПАРСЕРА")
print("=" * 100 + "\n")

# Find most likely rows
if "Revenue" in found_rows:
    rev_row = found_rows["Revenue"][0]["row"] if found_rows["Revenue"] else 100
    print(f"revenue_by_period = extract_row_values(ws, {rev_row}, 2, periods + 1)  # {found_rows['Revenue'][0]['label']}")

if "CAPEX" in found_rows:
    capex_row = found_rows["CAPEX"][0]["row"] if found_rows["CAPEX"] else 150
    print(f"capex_by_period = extract_row_values(ws, {capex_row}, 2, periods + 1)  # {found_rows['CAPEX'][0]['label']}")

if "OPEX" in found_rows:
    opex_row = found_rows["OPEX"][0]["row"] if found_rows["OPEX"] else 160
    print(f"opex_by_period = extract_row_values(ws, {opex_row}, 2, periods + 1)  # {found_rows['OPEX'][0]['label']}")

if "Кредит" in found_rows:
    loan_row = found_rows["Кредит"][0]["row"] if found_rows["Кредит"] else 220
    print(f"loan_drawdown = extract_row_values(ws, {loan_row}, 2, periods + 1)  # {found_rows['Кредит'][0]['label']}")

if "Проценты" in found_rows:
    int_row = found_rows["Проценты"][0]["row"] if found_rows["Проценты"] else 230
    print(f"interest_paid = extract_row_values(ws, {int_row}, 2, periods + 1)  # {found_rows['Проценты'][0]['label']}")

if "Погашение" in found_rows:
    rep_row = found_rows["Погашение"][0]["row"] if found_rows["Погашение"] else 240
    print(f"loan_repayment = extract_row_values(ws, {rep_row}, 2, periods + 1)  # {found_rows['Погашение'][0]['label']}")

if "FCF" in found_rows:
    fcf_row = found_rows["FCF"][0]["row"] if found_rows["FCF"] else 370
    print(f"fcf_by_period = extract_row_values(ws, {fcf_row}, 2, periods + 1)  # {found_rows['FCF'][0]['label']}")

print("\n")
wb.close()
print("[OK] Analysis complete!")

