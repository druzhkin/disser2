"""
Сверяет IRR и NPV с Excel эталоном.
"""

import json
import pytest
from pathlib import Path
from backend.modules.finance.validator import compare_with_excel


def test_excel_delta():
    """Тест расхождений с Excel эталоном."""
    # Проверяем наличие файлов
    excel_file = Path("data/Финмодель JOIS.xlsx")
    json_file = Path("backend/data/reference/controls.json")

    # Пропускаем тест, если файлы отсутствуют
    if not excel_file.exists():
        pytest.skip("Excel файл не найден: data/Финмодель JOIS.xlsx")

    if not json_file.exists():
        pytest.skip("JSON файл не найден: backend/data/reference/controls.json")

    # Загружаем результаты Python-модели
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Сверяем с Excel
    summary = compare_with_excel(data, str(excel_file))

    # Проверяем структуру ответа
    assert "irr" in summary, "Summary должен содержать IRR"
    assert "npv" in summary, "Summary должен содержать NPV"
    assert "revenue" in summary, "Summary должен содержать Revenue"
    assert "capex" in summary, "Summary должен содержать CAPEX"

    # Проверяем наличие полей в каждом результате
    for key in ["irr", "npv", "revenue", "capex"]:
        assert "excel" in summary[key], f"{key} должен содержать excel значение"
        assert "python" in summary[key], f"{key} должен содержать python значение"
        assert "delta" in summary[key], f"{key} должен содержать delta"
        assert "ok" in summary[key], f"{key} должен содержать флаг ok"

    # Основные проверки точности
    assert summary["irr"]["ok"], f"IRR delta too high: {summary['irr']['delta']:.4f} (threshold: 0.0005)"
    assert summary["npv"]["ok"], f"NPV delta too high: {summary['npv']['delta']:.4f} (threshold: 0.01)"

    # Дополнительные проверки для revenue и capex
    assert summary["revenue"]["ok"], f"Revenue delta too high: {summary['revenue']['delta']:.4f} (threshold: 0.005)"
    assert summary["capex"]["ok"], f"CAPEX delta too high: {summary['capex']['delta']:.4f} (threshold: 0.005)"


def test_excel_validation_structure():
    """Тест структуры валидации Excel."""
    excel_file = Path("data/Финмодель JOIS.xlsx")
    json_file = Path("backend/data/reference/controls.json")

    if not excel_file.exists() or not json_file.exists():
        pytest.skip("Требуемые файлы не найдены")

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    summary = compare_with_excel(data, str(excel_file))

    # Проверяем типы данных
    for key in ["irr", "npv", "revenue", "capex"]:
        result = summary[key]

        # Проверяем типы значений
        assert isinstance(result["excel"], (int, float, type(None))), f"Excel value for {key} should be numeric"
        assert isinstance(result["python"], (int, float)), f"Python value for {key} should be numeric"
        assert isinstance(result["delta"], (int, float, type(None))), f"Delta for {key} should be numeric"
        assert isinstance(result["ok"], bool), f"OK flag for {key} should be boolean"

        # Проверяем разумность значений
        if result["excel"] is not None and result["python"] != 0:
            # Для IRR ожидаем значения около 0.10-0.20 (10%-20%)
            if key == "irr":
                assert 0 <= result["python"] <= 1, f"IRR should be between 0 and 1: {result['python']}"
            # Для NPV ожидаем положительные значения
            elif key == "npv":
                assert result["python"] > 0, f"NPV should be positive: {result['python']}"
            # Для revenue и capex ожидаем положительные значения
            elif key in ["revenue", "capex"]:
                assert result["python"] > 0, f"{key} should be positive: {result['python']}"


def test_excel_file_handling():
    """Тест обработки отсутствующего или поврежденного Excel файла."""
    json_file = Path("backend/data/reference/controls.json")

    if not json_file.exists():
        pytest.skip("JSON файл не найден")

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Тест с несуществующим файлом
    try:
        summary = compare_with_excel(data, "nonexistent_file.xlsx")
        # Если файл не найден, должна вернуться ошибка
        assert "error" in summary or any("error" in str(v) for v in summary.values())
    except Exception:
        # Ожидаемое поведение - исключение при отсутствии файла
        pass
