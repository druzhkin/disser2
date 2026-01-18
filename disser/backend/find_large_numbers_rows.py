"""Find rows with large numbers (billions) in FM sheet."""

import openpyxl
import os

file_path = os.path.join(
    os.path.dirname(__file__),
    "data",
    "Финмодель JOIS.xlsx"
)

wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb["ФМ"]

print("=" * 100)
print("SEARCH FOR ROWS WITH LARGE NUMBERS")
print("=" * 100)

print(f"\nSheet size: {ws.max_row} rows x {ws.max_column} columns")

# Find rows where sum of values > 100 million
large_rows = []

for row in range(1, ws.max_row + 1):
    label = ws.cell(row=row, column=1).value

    if not label:
        continue

    # Sum all numeric values in row
    row_sum = 0
    row_values = []

    for col in range(2, ws.max_column + 1):
        val = ws.cell(row=row, column=col).value
        if isinstance(val, (int, float)):
            row_sum += abs(val)
            if abs(val) > 1000:  # Significant numbers
                row_values.append(val)

    # If sum > 100 million - important row
    if row_sum > 100_000_000:
        large_rows.append({
            "row": row,
            "label": str(label)[:80],
            "sum": row_sum,
            "count": len(row_values),
            "first_values": row_values[:5]
        })

# Sort by sum
large_rows.sort(key=lambda x: x["sum"], reverse=True)

print(f"\nFound rows with large numbers: {len(large_rows)}")
print("\nTop-20 rows:\n")

for item in large_rows[:20]:
    print(f"Row {item['row']}: {item['label']}")
    print(f"  Sum: {item['sum']:,.0f} rub = {item['sum']/1e9:.2f} billion")
    print(f"  Values: {item['count']}")

    # Show first 3 values
    if item['first_values']:
        vals_str = ", ".join([f"{v:,.0f}" for v in item['first_values'][:3]])
        print(f"  First: {vals_str}")
    print()

# Check etalon KPI rows
print("=" * 100)
print("CHECK ETALON KPI (Row 373-399)")
print("=" * 100 + "\n")

kpi_rows = [373, 379, 380, 381, 382, 383, 384, 386, 387, 388, 389, 390, 399]

for row in kpi_rows:
    label = ws.cell(row=row, column=1).value
    val = ws.cell(row=row, column=2).value

    if label:
        if isinstance(val, (int, float)):
            if abs(val) > 1000:
                val_str = f"{val:,.0f} = {val/1e9:.2f} billion"
            else:
                val_str = f"{val:.4f}"
        else:
            val_str = str(val)

        print(f"Row {row}: {str(label)[:60]} = {val_str}")

wb.close()

print("\n" + "=" * 100)
print("DONE")
print("=" * 100)

