"""Test FM parser."""

from backend.parsers.parse_fm import parse_fm

print("=" * 100)
print("TESTING FM PARSER")
print("=" * 100 + "\n")

fm = parse_fm()

print("TIMELINE:")
print(f"  Periods: {fm['timeline']['periods']}")
print(f"  Start: {fm['timeline']['start_date']}")
print(f"  End: {fm['timeline']['end_date']}")

print("\nREVENUE:")
print(f"  Total: {fm['revenue']['total']:,.0f} = {fm['revenue']['total']/1e9:.2f} млрд")
print(f"  Periods: {len(fm['revenue']['by_period'])}")
print(f"  First 5: {fm['revenue']['by_period'][:5]}")

print("\nCAPEX:")
print(f"  Total: {fm['capex']['total']:,.0f} = {fm['capex']['total']/1e9:.2f} млрд")
print(f"  Periods: {len(fm['capex']['by_period'])}")
print(f"  First 5: {fm['capex']['by_period'][:5]}")

print("\nKPI:")
print(f"  Net Profit: {fm['kpi']['net_profit']:,.0f} = {fm['kpi']['net_profit']/1e9:.2f} млрд")
print(f"  NPV: {fm['kpi']['npv']:,.0f} = {fm['kpi']['npv']/1e9:.2f} млрд")
print(f"  IRR: {fm['kpi']['irr']:.6f} = {fm['kpi']['irr']*100:.4f}%")
print(f"  LLCR: {fm['kpi']['llcr']:.4f}")

print("\n" + "=" * 100)
print("VALIDATION")
print("=" * 100 + "\n")

# Check expected values from screenshot
checks = [
    ("Periods", fm['timeline']['periods'], 97),
    ("Net Profit", fm['kpi']['net_profit'], 5871157253.144055, 1_000_000),
    ("NPV", fm['kpi']['npv'], 2745916544.22, 1_000_000),
    ("IRR", fm['kpi']['irr'], 0.025737, 0.00001),
    ("LLCR", fm['kpi']['llcr'], 1.2014, 0.001),
    ("Revenue > 1B", fm['revenue']['total'], 1_000_000_000, 0),
    ("CAPEX < -1B", fm['capex']['total'], -1_000_000_000, 0),
]

all_pass = True
for name, actual, expected, *tolerance in checks:
    tol = tolerance[0] if tolerance else 0
    if tol > 0:
        passed = abs(actual - expected) < tol
    else:
        # For boolean checks like CAPEX < -1B
        if "<" in name:
            passed = actual < expected
        elif ">" in name:
            passed = actual > expected
        else:
            passed = actual == expected

    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {actual}")
    if not passed:
        all_pass = False
        print(f"       Expected: {expected} (tolerance: {tol})")

print("\n" + "=" * 100)
if all_pass:
    print("ALL CHECKS PASSED!")
else:
    print("SOME CHECKS FAILED!")
print("=" * 100)

