#!/usr/bin/env python3
"""
Тест валидации финансовой модели против Excel эталона
"""

import os
import sys
import json
import pytest
import requests
from typing import Dict, Any

# Добавляем путь к корню проекта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    import pandas as pd
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    print("Warning: pandas/openpyxl not available, Excel validation will be skipped")
    EXCEL_AVAILABLE = False

# URL backend API
BASE_URL = "http://localhost:5003/api"

# Путь к Excel файлу
EXCEL_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'Финмодель JOIS.xlsx')


class ExcelValidator:
    """Класс для валидации результатов API против Excel эталона"""

    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.excel_data = None
        self.api_results = {}

    def load_excel_data(self):
        """Загружает данные из Excel файла"""
        if not os.path.exists(self.excel_path):
            raise FileNotFoundError(f"Excel file not found: {self.excel_path}")

        try:
            # Читаем лист "ФМ" (финансовая модель)
            df = pd.read_excel(self.excel_path, sheet_name='ФМ', header=None)

            # Ищем ключевые строки
            excel_values = {}

            # Ищем строку "Выручка"
            revenue_row = None
            for idx, row in df.iterrows():
                if row.astype(str).str.contains('Выручка', case=False, na=False).any():
                    revenue_row = idx
                    break

            if revenue_row is not None:
                # Берем значения выручки (предполагаем квартальные данные)
                revenue_values = []
                for col in range(1, min(20, len(df.columns))):  # Проверяем до 20 колонок
                    val = df.iloc[revenue_row, col]
                    if pd.notna(val) and isinstance(val, (int, float)):
                        revenue_values.append(float(val))
                excel_values['revenue'] = revenue_values

            # Ищем строку "Капвложения" или "CAPEX"
            capex_row = None
            for idx, row in df.iterrows():
                if row.astype(str).str.contains('Капвложения|CAPEX', case=False, na=False).any():
                    capex_row = idx
                    break

            if capex_row is not None:
                capex_values = []
                for col in range(1, min(20, len(df.columns))):
                    val = df.iloc[capex_row, col]
                    if pd.notna(val) and isinstance(val, (int, float)):
                        capex_values.append(float(val))
                excel_values['capex'] = capex_values

            # Ищем строку "FCF" или "FCF"
            fcf_row = None
            for idx, row in df.iterrows():
                if row.astype(str).str.contains('FCF', case=False, na=False).any():
                    fcf_row = idx
                    break

            if fcf_row is not None:
                fcf_values = []
                for col in range(1, min(20, len(df.columns))):
                    val = df.iloc[fcf_row, col]
                    if pd.notna(val) and isinstance(val, (int, float)):
                        fcf_values.append(float(val))
                excel_values['fcf'] = fcf_values

            # Ищем итоговые KPI
            for idx, row in df.iterrows():
                row_str = row.astype(str).str.cat(sep=' ').lower()

                if 'irr' in row_str and ('итого' in row_str or 'total' in row_str):
                    # Ищем значение IRR в этой строке
                    for col in range(len(df.columns)):
                        val = df.iloc[idx, col]
                        if pd.notna(val) and isinstance(val, (int, float)) and 0 < val < 1:
                            excel_values['irr'] = float(val)
                            break

                if 'npv' in row_str and ('итого' in row_str or 'total' in row_str):
                    # Ищем значение NPV в этой строке
                    for col in range(len(df.columns)):
                        val = df.iloc[idx, col]
                        if pd.notna(val) and isinstance(val, (int, float)):
                            excel_values['npv'] = float(val)
                            break

            self.excel_data = excel_values
            return excel_values

        except Exception as e:
            print(f"Error loading Excel data: {e}")
            self.excel_data = {}
            return {}

    def get_api_result(self, test_case: str = "default") -> Dict[str, Any]:
        """Получает результат от API"""
        try:
            # Тестовый запрос
            payload = {
                "site": {
                    "name": "Тест для Excel валидации",
                    "cadNumber": "77:04:0003006:5823",
                    "ownership": "аренда",
                    "areaGa": 8.4,
                    "densityM2PerHa": 30000
                },
                "structure": [{"code": "ЖИЛЬЕ", "areaM2": 21000}],
                "prices": {"resiPrice": 350000},
                "costs": {},
                "calendar": {
                    "preDevQuarters": 4,
                    "designQuarters": 4,
                    "constructionQuarters": 12,
                    "landscapingQuarters": 4
                },
                "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
            }

            response = requests.post(f"{BASE_URL}/finance/calc", json=payload, timeout=30)

            if response.status_code == 200:
                result = response.json()
                self.api_results[test_case] = result
                return result
            else:
                print(f"API request failed: {response.status_code} - {response.text}")
                return {}

        except Exception as e:
            print(f"Error getting API result: {e}")
            return {}

    def compare_values(self, api_result: Dict[str, Any], tolerance_pct: float = 1.0) -> Dict[str, Any]:
        """Сравнивает API результаты с Excel данными"""
        if not self.excel_data:
            return {"error": "Excel data not loaded"}

        comparison = {
            "kpi_comparison": {},
            "cashflow_comparison": {},
            "overall_status": "unknown"
        }

        # Сравниваем KPI
        if 'kpi' in api_result:
            api_kpi = api_result['kpi']

            # IRR сравнение
            if 'irr' in self.excel_data and 'irrAnnual' in api_kpi:
                excel_irr = self.excel_data['irr']
                api_irr = api_kpi['irrAnnual']
                diff_pct = abs((api_irr - excel_irr) / excel_irr * 100) if excel_irr != 0 else 0

                comparison["kpi_comparison"]["irr"] = {
                    "excel": excel_irr,
                    "api": api_irr,
                    "difference_pct": diff_pct,
                    "within_tolerance": diff_pct <= tolerance_pct
                }

            # NPV сравнение
            if 'npv' in self.excel_data and 'npv' in api_kpi:
                excel_npv = self.excel_data['npv']
                api_npv = api_kpi['npv']
                diff_pct = abs((api_npv - excel_npv) / abs(excel_npv) * 100) if excel_npv != 0 else 0

                comparison["kpi_comparison"]["npv"] = {
                    "excel": excel_npv,
                    "api": api_npv,
                    "difference_pct": diff_pct,
                    "within_tolerance": diff_pct <= tolerance_pct
                }

        # Сравниваем cashflow если есть данные
        if 'cashflow' in api_result and 'fcf' in self.excel_data:
            api_fcf = [row.get('fcf', 0) for row in api_result['cashflow']]
            excel_fcf = self.excel_data['fcf']

            # Сравниваем первые min(len) значений
            min_len = min(len(api_fcf), len(excel_fcf))
            fcf_matches = 0

            for i in range(min_len):
                api_val = api_fcf[i]
                excel_val = excel_fcf[i]

                # Проверяем знак (положительный/отрицательный)
                if (api_val > 0 and excel_val > 0) or (api_val < 0 and excel_val < 0):
                    fcf_matches += 1

            comparison["cashflow_comparison"] = {
                "total_points": min_len,
                "matching_signs": fcf_matches,
                "match_percentage": (fcf_matches / min_len * 100) if min_len > 0 else 0
            }

        # Определяем общий статус
        kpi_ok = all(
            comp.get("within_tolerance", False)
            for comp in comparison["kpi_comparison"].values()
        )
        fcf_ok = comparison["cashflow_comparison"].get("match_percentage", 0) >= 80

        if kpi_ok and fcf_ok:
            comparison["overall_status"] = "passed"
        elif kpi_ok or fcf_ok:
            comparison["overall_status"] = "partial"
        else:
            comparison["overall_status"] = "failed"

        return comparison


def test_excel_validation():
    """Основной тест Excel валидации"""
    if not EXCEL_AVAILABLE:
        pytest.skip("pandas/openpyxl not available")

    validator = ExcelValidator(EXCEL_FILE)

    # Загружаем Excel данные
    excel_data = validator.load_excel_data()
    assert len(excel_data) > 0, "Не удалось загрузить данные из Excel"

    # Получаем API результат
    api_result = validator.get_api_result()
    assert len(api_result) > 0, "Не удалось получить результат от API"

    # Сравниваем
    comparison = validator.compare_values(api_result)

    print(f"\n📊 Excel Validation Results:")
    print(f"Excel data loaded: {list(excel_data.keys())}")
    print(f"API result keys: {list(api_result.keys())}")

    if comparison["kpi_comparison"]:
        print(f"KPI Comparison:")
        for kpi_name, comp in comparison["kpi_comparison"].items():
            print(f"  {kpi_name.upper()}: Excel={comp['excel']:.4f}, API={comp['api']:.4f}, "
                  f"Diff={comp['difference_pct']:.2f}%, OK={comp['within_tolerance']}")

    if comparison["cashflow_comparison"]:
        cf_comp = comparison["cashflow_comparison"]
        print(f"Cashflow: {cf_comp['matching_signs']}/{cf_comp['total_points']} signs match "
              f"({cf_comp['match_percentage']:.1f}%)")

    print(f"Overall status: {comparison['overall_status']}")

    # Проверяем, что валидация успешна
    assert comparison["overall_status"] in ["passed", "partial"], \
        f"Excel validation failed: {comparison}"

    # Для полного успеха проверяем KPI
    if comparison["kpi_comparison"]:
        for comp in comparison["kpi_comparison"].values():
            assert comp["within_tolerance"], \
                f"KPI validation failed: difference {comp['difference_pct']:.2f}% > 1%"


if __name__ == "__main__":
    print("🔬 Запуск Excel валидации финансовой модели...")

    try:
        if not EXCEL_AVAILABLE:
            print("❌ pandas/openpyxl не установлены")
            exit(1)

        validator = ExcelValidator(EXCEL_FILE)

        # Загружаем Excel
        print("📖 Загрузка данных из Excel...")
        excel_data = validator.load_excel_data()
        print(f"✅ Загружено полей: {len(excel_data)}")
        for key, value in excel_data.items():
            if isinstance(value, list):
                print(f"   {key}: {len(value)} значений")
            else:
                print(f"   {key}: {value}")

        # Получаем API результат
        print("\n🌐 Получение данных от API...")
        api_result = validator.get_api_result()
        print(f"✅ API ответ получен, ключи: {list(api_result.keys())}")

        # Сравниваем
        print("\n⚖️ Сравнение результатов...")
        comparison = validator.compare_values(api_result)

        print("\n📊 ИТОГИ ВАЛИДАЦИИ:")
        print(f"Статус: {comparison['overall_status'].upper()}")

        if comparison["kpi_comparison"]:
            print("KPI сравнение:")
            for kpi_name, comp in comparison["kpi_comparison"].items():
                status_icon = "✅" if comp['within_tolerance'] else "❌"
                print(f"   {status_icon} {kpi_name.upper()}: отклонение {comp['difference_pct']:.2f}%")

        if comparison["cashflow_comparison"]:
            cf_comp = comparison["cashflow_comparison"]
            match_pct = cf_comp['match_percentage']
            status_icon = "✅" if match_pct >= 80 else "❌"
            print(f"   {status_icon} Cashflow: совпадение знаков {match_pct:.1f}%")

        # Финальный вердикт
        if comparison["overall_status"] == "passed":
            print("\n🎉 Excel валидация ПРОЙДЕНА! Финансовая модель соответствует эталону.")
        elif comparison["overall_status"] == "partial":
            print("\n⚠️ Excel валидация ЧАСТИЧНО ПРОЙДЕНА. Требуется дополнительная проверка.")
        else:
            print("\n❌ Excel валидация НЕ ПРОЙДЕНА. Необходимо исправление модели.")

    except Exception as e:
        print(f"❌ Ошибка валидации: {e}")
        exit(1)
