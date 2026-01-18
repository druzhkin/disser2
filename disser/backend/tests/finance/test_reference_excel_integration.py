"""
Тест интеграции Python-модели с Excel (лист 'ФМ').

Проверяет, что IRR, NPV, Revenue и CAPEX совпадают в пределах допуска.
"""

import json
from pathlib import Path
from backend.modules.finance.validator import compare_with_excel

DATA_DIR = Path("data")
EXCEL_FILE = DATA_DIR / "Финмодель JOIS.xlsx"
RESULT_JSON = DATA_DIR / "reference" / "controls.json"


def test_compare_with_excel_passes():
    assert EXCEL_FILE.exists(), "Excel file not found"

    assert RESULT_JSON.exists(), "controls.json missing"

    # Загружаем результаты Python-модели
    with open(RESULT_JSON, "r", encoding="utf-8") as f:
        result = json.load(f)

    summary = compare_with_excel(result, EXCEL_FILE)

    # Проверки на основе допусков
    assert summary["irr"]["ok"], f"IRR deviation too large: {summary['irr']['delta']}"
    assert summary["npv"]["ok"], f"NPV deviation too large: {summary['npv']['delta']}"
    assert summary["revenue"]["ok"], f"Revenue deviation too large: {summary['revenue']['delta']}"
    assert summary["capex"]["ok"], f"CAPEX deviation too large: {summary['capex']['delta']}"
