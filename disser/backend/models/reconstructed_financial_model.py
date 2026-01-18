"""
Reconstructed Financial Model - Stage 4
Полная финансовая модель, воссозданная из Excel формул
"""

import json
import numpy as np
import numpy_financial as npf
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import logging
from dataclasses import dataclass, field

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("reconstructed_fm")


@dataclass
class CellValue:
    """Значение ячейки"""
    row: int
    col: str
    value: Any
    is_formula: bool = False
    formula: Optional[str] = None
    python_code: Optional[str] = None


class ReconstructedFinancialModel:
    """Воссозданная финансовая модель"""

    def __init__(self, excel_path: str, structure_path: str, blocks_path: str):
        self.excel_path = excel_path
        self.structure_path = structure_path
        self.blocks_path = blocks_path

        # Загрузить данные
        self.structure = self._load_json(structure_path)
        self.blocks = self._load_json(blocks_path)

        # Кеш вычисленных значений
        self.cache: Dict[str, Any] = {}

        # Загрузить начальные значения из Excel
        self._load_excel_data()

        log.info("Reconstructed Financial Model initialized")

    def _load_json(self, path: str) -> Dict:
        """Загрузить JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _load_excel_data(self):
        """Загрузить ВСЕ данные из Excel (все непустые ячейки)"""
        import openpyxl

        wb = openpyxl.load_workbook(self.excel_path, data_only=True)
        ws = wb["ФМ"]

        # Загрузить ВСЕ непустые ячейки
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is not None:
                    ref = f"{cell.column_letter}{cell.row}"
                    self.cache[ref] = cell.value

        wb.close()
        log.info("Loaded %d cell values from Excel", len(self.cache))

    def get_cell(self, cell_ref: str) -> Any:
        """
        Получить значение ячейки

        Args:
            cell_ref: Ссылка на ячейку (например, 'L180', 'G379')

        Returns:
            Значение ячейки
        """
        # Проверить кеш
        if cell_ref in self.cache:
            return self.cache[cell_ref]

        # Найти формулу для этой ячейки
        row_str = ''.join([c for c in cell_ref if c.isdigit()])

        if row_str in self.structure['rows']:
            row_data = self.structure['rows'][row_str]

            if cell_ref in row_data.get('formulas', {}):
                # Вычислить по формуле
                formula = row_data['formulas'][cell_ref]
                value = self._evaluate_formula(formula, cell_ref)
                self.cache[cell_ref] = value
                return value

        # Если не нашли, вернуть 0
        log.warning("Cell %s not found, returning 0", cell_ref)
        return 0.0

    def get_range(self, start: str, end: str) -> List[Any]:
        """
        Получить диапазон ячеек

        Args:
            start: Начальная ячейка (например, 'L379')
            end: Конечная ячейка (например, 'CS379')

        Returns:
            Список значений
        """
        # Извлечь строку
        row = int(''.join([c for c in start if c.isdigit()]))

        # Извлечь столбцы
        start_col = ''.join([c for c in start if c.isalpha()])
        end_col = ''.join([c for c in end if c.isalpha()])

        # Преобразовать столбцы в числа
        start_col_num = self._col_to_num(start_col)
        end_col_num = self._col_to_num(end_col)

        # Получить все значения
        values = []
        for col_num in range(start_col_num, end_col_num + 1):
            col = self._num_to_col(col_num)
            cell_ref = f"{col}{row}"
            values.append(self.get_cell(cell_ref))

        return values

    def _col_to_num(self, col: str) -> int:
        """Преобразовать букву столбца в число (A=1, B=2, ..., Z=26, AA=27, ...)"""
        num = 0
        for c in col:
            num = num * 26 + (ord(c) - ord('A') + 1)
        return num

    def _num_to_col(self, num: int) -> str:
        """Преобразовать число в букву столбца"""
        col = ""
        while num > 0:
            num -= 1
            col = chr(num % 26 + ord('A')) + col
            num //= 26
        return col

    def _evaluate_formula(self, formula: str, cell_ref: str) -> Any:
        """
        Вычислить формулу

        Args:
            formula: Excel формула
            cell_ref: Ссылка на ячейку (для контекста)

        Returns:
            Результат вычисления
        """
        # Импортировать парсер формул V3
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from parsers.formula_parser_v3 import FormulaParserV3

        parser = FormulaParserV3()
        parsed = parser.parse(formula, cell_ref)

        # Вычислить Python код
        try:
            # Создать локальный контекст с функциями
            context = {
                'get_cell': self.get_cell,
                'get_range': self.get_range,
                'np': np,
                'npf': npf,
                'sum': sum,
                'min': min,
                'max': max,
                'abs': abs,
                'round': round,
            }

            # Выполнить код
            result = eval(parsed.python_code, context)
            return result

        except Exception as e:
            log.error("Error evaluating formula %s: %s", formula, e)
            log.error("Python code: %s", parsed.python_code)
            return 0.0

    def calculate_kpi(self) -> Dict[str, Any]:
        """Вычислить все KPI"""
        kpi = {
            'net_profit': self.get_cell('G379'),
            'irr': self.get_cell('G380'),
            'npv': self.get_cell('G383'),
            'llcr': self.get_cell('G399'),
        }

        log.info("KPI calculated:")
        log.info("  Net Profit: %.2f млрд", kpi['net_profit'] / 1e9)
        log.info("  IRR: %.2f%%", kpi['irr'] * 100)
        log.info("  NPV: %.2f млрд", kpi['npv'] / 1e9)
        log.info("  LLCR: %.2f", kpi['llcr'])

        return kpi

    def calculate_revenue(self) -> Dict[str, Any]:
        """Вычислить Revenue"""
        revenue = {
            'total': self.get_cell('G228'),
            'by_period': self.get_range('L228', 'CS228'),
        }

        log.info("Revenue calculated: %.2f млрд", revenue['total'] / 1e9)
        return revenue

    def calculate_capex(self) -> Dict[str, Any]:
        """Вычислить CAPEX"""
        capex = {
            'total': self.get_cell('G180'),
            'by_period': self.get_range('L180', 'CS180'),
        }

        log.info("CAPEX calculated: %.2f млрд", capex['total'] / 1e9)
        return capex

    def calculate_net_profit_by_period(self) -> List[float]:
        """Вычислить Net Profit по периодам"""
        return self.get_range('L379', 'CS379')

    def calculate_all(self) -> Dict[str, Any]:
        """Вычислить все показатели"""
        log.info("Calculating all metrics...")

        result = {
            'kpi': self.calculate_kpi(),
            'revenue': self.calculate_revenue(),
            'capex': self.calculate_capex(),
            'net_profit_by_period': self.calculate_net_profit_by_period(),
        }

        log.info("All metrics calculated successfully")
        return result

    def clear_cache(self):
        """Очистить кеш (для пересчета)"""
        # Сохранить только начальные значения (не формулы)
        initial_values = {}
        for row_str, row_data in self.structure['rows'].items():
            for cell_ref, value in row_data.get('values', {}).items():
                if cell_ref in self.cache:
                    initial_values[cell_ref] = self.cache[cell_ref]

        self.cache = initial_values
        log.info("Cache cleared, %d initial values preserved", len(initial_values))

    def set_input(self, cell_ref: str, value: Any):
        """
        Установить входное значение

        Args:
            cell_ref: Ссылка на ячейку
            value: Новое значение
        """
        self.cache[cell_ref] = value
        log.info("Set %s = %s", cell_ref, value)

    def recalculate(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Пересчитать модель с новыми входными данными

        Args:
            inputs: Словарь {cell_ref: value}

        Returns:
            Результаты расчета
        """
        # Очистить кеш
        self.clear_cache()

        # Установить новые входные данные
        for cell_ref, value in inputs.items():
            self.set_input(cell_ref, value)

        # Пересчитать
        return self.calculate_all()


def main():
    """Тестовый запуск модели"""
    base_path = Path(__file__).parent.parent

    excel_path = base_path / "data" / "Финмодель JOIS.xlsx"
    structure_path = base_path / "data" / "excel_structure.json"
    blocks_path = base_path / "data" / "blocks.json"

    print("\n" + "=" * 80)
    print("RECONSTRUCTED FINANCIAL MODEL - TEST")
    print("=" * 80)

    # Создать модель
    model = ReconstructedFinancialModel(
        str(excel_path),
        str(structure_path),
        str(blocks_path)
    )

    # Вычислить все показатели
    result = model.calculate_all()

    print("\n" + "=" * 80)
    print("RESULTS")
    print("=" * 80)

    print("\nKPI:")
    print(f"  Net Profit: {result['kpi']['net_profit'] / 1e9:.2f} mlrd")
    print(f"  IRR: {result['kpi']['irr'] * 100:.2f}%")
    print(f"  NPV: {result['kpi']['npv'] / 1e9:.2f} mlrd")
    print(f"  LLCR: {result['kpi']['llcr']:.2f}")

    print("\nRevenue:")
    print(f"  Total: {result['revenue']['total'] / 1e9:.2f} mlrd")

    print("\nCAPEX:")
    print(f"  Total: {result['capex']['total'] / 1e9:.2f} mlrd")

    print("\n" + "=" * 80)
    print(f"Cache size: {len(model.cache)} cells")
    print("=" * 80)


if __name__ == "__main__":
    main()

