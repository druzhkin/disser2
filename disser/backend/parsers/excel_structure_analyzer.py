"""
Excel Structure Analyzer - Stage 1
Извлекает ВСЕ формулы из финмодели и строит граф зависимостей
"""

import openpyxl
import json
import re
import logging
from typing import Dict, List, Set, Any, Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("excel_structure_analyzer")


class ExcelStructureAnalyzer:
    """Анализатор структуры Excel финмодели"""

    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.wb = None
        self.ws = None
        self.structure = {
            "metadata": {},
            "rows": {},
            "dependencies": {},
            "input_cells": [],
            "output_cells": [],
            "formula_groups": {}
        }

    def analyze(self) -> Dict[str, Any]:
        """Выполнить полный анализ структуры"""
        log.info("Starting Excel structure analysis: %s", self.excel_path)

        # Загрузить Excel БЕЗ data_only (с формулами!)
        self.wb = openpyxl.load_workbook(self.excel_path, data_only=False)
        self.ws = self.wb["ФМ"]

        # Метаданные
        self._extract_metadata()

        # Извлечь все формулы
        self._extract_all_formulas()

        # Построить граф зависимостей
        self._build_dependency_graph()

        # Найти входные и выходные ячейки
        self._identify_input_output_cells()

        # Группировать формулы
        self._group_formulas()

        # Закрыть файл
        self.wb.close()

        log.info("Analysis complete. Found %d rows with formulas", len(self.structure["rows"]))
        return self.structure

    def _extract_metadata(self):
        """Извлечь метаданные листа"""
        self.structure["metadata"] = {
            "sheet_name": "ФМ",
            "max_row": self.ws.max_row,
            "max_column": self.ws.max_column,
            "total_cells": self.ws.max_row * self.ws.max_column
        }
        log.info("Metadata: %d rows x %d columns", self.ws.max_row, self.ws.max_column)

    def _extract_all_formulas(self):
        """Извлечь ВСЕ формулы из листа"""
        log.info("Extracting all formulas...")

        formula_count = 0
        value_count = 0

        # Сканировать критичные строки (известные KPI и финансовые потоки)
        critical_rows = [
            # KPI
            379,  # Net Profit
            380,  # IRR
            383,  # NPV
            399,  # LLCR
            # Финансовые потоки
            228,  # Revenue
            180,  # CAPEX
            # Предположительно другие важные строки
            368, 370, 371, 372,  # Зависимости Net Profit
            243, 253,            # Зависимости Revenue
        ]

        # Сканировать все критичные строки + периодические данные
        rows_to_scan = set(critical_rows)

        # Добавить строки вокруг критичных (контекст)
        for row in list(rows_to_scan):
            for offset in range(-5, 6):  # ±5 строк
                rows_to_scan.add(row + offset)

        # Отфильтровать недопустимые номера строк
        rows_to_scan = {r for r in rows_to_scan if 1 <= r <= self.ws.max_row}

        log.info("Scanning %d critical rows...", len(rows_to_scan))

        for row in sorted(rows_to_scan):
            row_data = self._extract_row(row)
            if row_data:
                self.structure["rows"][str(row)] = row_data
                formula_count += len(row_data["formulas"])
                value_count += len(row_data["values"])

        log.info("Extracted %d formulas and %d values from %d rows",
                 formula_count, value_count, len(self.structure["rows"]))

    def _extract_row(self, row: int) -> Optional[Dict[str, Any]]:
        """Извлечь данные из строки"""
        row_data = {
            "row": row,
            "label": None,
            "formulas": {},
            "values": {},
            "has_formulas": False
        }

        # Попробовать найти label в Column A или B
        label_a = self.ws.cell(row=row, column=1).value
        label_b = self.ws.cell(row=row, column=2).value
        if isinstance(label_a, str) and label_a.strip():
            row_data["label"] = label_a.strip()
        elif isinstance(label_b, str) and label_b.strip():
            row_data["label"] = label_b.strip()

        # Сканировать важные столбцы
        important_cols = [7]  # Column G (итоги)
        important_cols.extend(range(12, 30))  # Columns L-AD (первые 18 периодов)

        for col in important_cols:
            cell = self.ws.cell(row=row, column=col)
            col_letter = openpyxl.utils.get_column_letter(col)
            cell_ref = f"{col_letter}{row}"

            if isinstance(cell.value, str) and cell.value.startswith('='):
                # Это формула
                row_data["formulas"][cell_ref] = cell.value
                row_data["has_formulas"] = True
            elif cell.value is not None:
                # Это значение
                row_data["values"][cell_ref] = cell.value

        # Вернуть только если есть данные
        if row_data["has_formulas"] or len(row_data["values"]) > 0:
            return row_data
        return None

    def _build_dependency_graph(self):
        """Построить граф зависимостей между строками"""
        log.info("Building dependency graph...")

        # Регулярное выражение для поиска ссылок на ячейки
        cell_ref_pattern = re.compile(r'([A-Z]+)(\d+)')

        for row_str, row_data in self.structure["rows"].items():
            dependencies = set()

            # Анализировать каждую формулу
            for cell_ref, formula in row_data["formulas"].items():
                # Найти все ссылки на ячейки в формуле
                matches = cell_ref_pattern.findall(formula)
                for col_letter, ref_row in matches:
                    dependencies.add(int(ref_row))

            # Удалить саму строку из зависимостей
            dependencies.discard(int(row_str))

            if dependencies:
                self.structure["dependencies"][row_str] = sorted(list(dependencies))

        log.info("Dependency graph built: %d rows have dependencies",
                 len(self.structure["dependencies"]))

    def _identify_input_output_cells(self):
        """Идентифицировать входные и выходные ячейки"""
        log.info("Identifying input/output cells...")

        # Выходные ячейки (KPI) - известные строки
        output_rows = [379, 380, 383, 399, 228, 180]

        for row in output_rows:
            row_str = str(row)
            if row_str in self.structure["rows"]:
                row_data = self.structure["rows"][row_str]
                self.structure["output_cells"].append({
                    "row": row,
                    "label": row_data["label"],
                    "formulas": row_data["formulas"]
                })

        # Входные ячейки - ячейки БЕЗ формул (только значения)
        for row_str, row_data in self.structure["rows"].items():
            if not row_data["has_formulas"] and len(row_data["values"]) > 0:
                self.structure["input_cells"].append({
                    "row": int(row_str),
                    "label": row_data["label"],
                    "values": row_data["values"]
                })

        log.info("Found %d output cells and %d input cells",
                 len(self.structure["output_cells"]),
                 len(self.structure["input_cells"]))

    def _group_formulas(self):
        """Группировать формулы по типу"""
        log.info("Grouping formulas...")

        groups = {
            "sum": [],
            "irr": [],
            "npv": [],
            "arithmetic": [],
            "other": []
        }

        for row_str, row_data in self.structure["rows"].items():
            for cell_ref, formula in row_data["formulas"].items():
                formula_upper = formula.upper()

                if "SUM(" in formula_upper:
                    groups["sum"].append({"cell": cell_ref, "formula": formula, "row": int(row_str)})
                elif "IRR(" in formula_upper:
                    groups["irr"].append({"cell": cell_ref, "formula": formula, "row": int(row_str)})
                elif "NPV(" in formula_upper:
                    groups["npv"].append({"cell": cell_ref, "formula": formula, "row": int(row_str)})
                elif any(op in formula for op in ['+', '-', '*', '/']):
                    groups["arithmetic"].append({"cell": cell_ref, "formula": formula, "row": int(row_str)})
                else:
                    groups["other"].append({"cell": cell_ref, "formula": formula, "row": int(row_str)})

        self.structure["formula_groups"] = groups

        for group_name, formulas in groups.items():
            log.info("  %s: %d formulas", group_name, len(formulas))

    def save_to_json(self, output_path: str):
        """Сохранить структуру в JSON"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.structure, f, indent=2, ensure_ascii=False)
        log.info("Structure saved to: %s", output_path)


def main():
    """Запустить анализ"""
    excel_path = Path(__file__).parent.parent / "data" / "Финмодель JOIS.xlsx"
    output_path = Path(__file__).parent.parent / "data" / "excel_structure.json"

    analyzer = ExcelStructureAnalyzer(str(excel_path))
    structure = analyzer.analyze()
    analyzer.save_to_json(str(output_path))

    # Вывести краткую сводку
    print("\n" + "=" * 80)
    print("EXCEL STRUCTURE ANALYSIS - SUMMARY")
    print("=" * 80)
    print(f"\nRows analyzed: {len(structure['rows'])}")
    print(f"Total formulas: {sum(len(r['formulas']) for r in structure['rows'].values())}")
    print(f"Dependencies: {len(structure['dependencies'])}")
    print(f"Input cells: {len(structure['input_cells'])}")
    print(f"Output cells: {len(structure['output_cells'])}")

    print("\nFormula groups:")
    for group_name, formulas in structure["formula_groups"].items():
        print(f"  {group_name}: {len(formulas)}")

    print("\nKey output cells:")
    for cell in structure["output_cells"]:
        print(f"  Row {cell['row']}: {cell['label']}")
        for cell_ref, formula in list(cell['formulas'].items())[:1]:  # Первая формула
            print(f"    {cell_ref}: {formula[:80]}")

    print("\n" + "=" * 80)
    print(f"Full structure saved to: {output_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()

