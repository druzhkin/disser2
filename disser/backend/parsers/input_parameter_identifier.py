"""
Input Parameter Identifier - Stage 5
Идентификация входных параметров финмодели
"""

import json
from pathlib import Path
from typing import Dict, List, Set, Any, Optional
import openpyxl
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("input_param_identifier")


class InputParameterIdentifier:
    """Идентификатор входных параметров"""

    def __init__(self, excel_path: str, structure_path: str):
        self.excel_path = excel_path
        self.structure_path = structure_path

        # Загрузить структуру
        with open(structure_path, 'r', encoding='utf-8') as f:
            self.structure = json.load(f)

        # Результаты
        self.input_params: Dict[str, Dict[str, Any]] = {}
        self.formula_cells: Set[str] = set()
        self.value_cells: Set[str] = set()

    def identify(self) -> Dict[str, Dict[str, Any]]:
        """
        Идентифицировать входные параметры

        Returns:
            {
                cell_ref: {
                    'value': значение,
                    'name': описание (из соседней ячейки),
                    'row': номер строки,
                    'col': буква столбца
                }
            }
        """
        log.info("Идентификация входных параметров...")

        # 1. Найти все ячейки с формулами
        for row_str, row_data in self.structure['rows'].items():
            for cell_ref in row_data.get('formulas', {}).keys():
                self.formula_cells.add(cell_ref)

        log.info(f"Найдено {len(self.formula_cells)} ячеек с формулами")

        # 2. Загрузить Excel
        wb = openpyxl.load_workbook(self.excel_path, data_only=False)
        ws = wb["ФМ"]

        # 3. Найти все ячейки со значениями (не формулами)
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is not None:
                    ref = f"{cell.column_letter}{cell.row}"

                    # Если это не формула, то это входной параметр
                    if ref not in self.formula_cells:
                        self.value_cells.add(ref)

                        # Попытаться найти описание (в соседней ячейке слева)
                        name = self._find_name(ws, cell)

                        # Преобразовать value в сериализуемый тип
                        value = self._serialize_value(cell.value)

                        self.input_params[ref] = {
                            'value': value,
                            'name': name,
                            'row': cell.row,
                            'col': cell.column_letter,
                            'type': type(cell.value).__name__
                        }

        wb.close()

        log.info(f"Найдено {len(self.value_cells)} ячеек со значениями (входные параметры)")
        log.info(f"Идентифицировано {len(self.input_params)} входных параметров")

        return self.input_params

    def _serialize_value(self, value: Any) -> Any:
        """
        Преобразовать значение в сериализуемый тип
        """
        if value is None:
            return None

        # Примитивные типы
        if isinstance(value, (str, int, float, bool)):
            return value

        # Даты
        if hasattr(value, 'isoformat'):
            return value.isoformat()

        # Все остальное → строка
        return str(value)

    def _find_name(self, ws: openpyxl.worksheet.worksheet.Worksheet, cell: openpyxl.cell.cell.Cell) -> str:
        """
        Найти описание параметра

        Стратегия:
        1. Посмотреть в ячейку слева (обычно там название)
        2. Если там пусто, посмотреть в A{row} (название строки)
        3. Если и там пусто, вернуть "Unknown"
        """
        # 1. Посмотреть слева
        if cell.column > 1:
            left_cell = ws.cell(cell.row, cell.column - 1)
            if left_cell.value and isinstance(left_cell.value, str):
                return left_cell.value.strip()

        # 2. Посмотреть в колонку A
        a_cell = ws.cell(cell.row, 1)
        if a_cell.value and isinstance(a_cell.value, str):
            return a_cell.value.strip()

        # 3. Неизвестно
        return "Unknown"

    def get_key_params(self) -> Dict[str, Dict[str, Any]]:
        """
        Получить ключевые входные параметры

        Ключевые параметры:
        - Площади (housing, commercial, infra)
        - Цены (price_per_sqm, parking_price)
        - Ставки (discount_rate, tax_rate)
        - Периоды (construction_period, sales_period)
        - CAPEX (construction_cost, land_cost)
        """
        key_words = [
            'площад', 'жил', 'коммерц', 'инфрастр',
            'цен', 'ставк', 'процент', 'дискон',
            'период', 'срок', 'год', 'квартал',
            'стоимост', 'капиталов', 'земл',
            'parking', 'место', 'машин'
        ]

        key_params = {}

        for cell_ref, param in self.input_params.items():
            name_lower = param['name'].lower()

            # Проверить, содержит ли название ключевые слова
            if any(word in name_lower for word in key_words):
                key_params[cell_ref] = param

        log.info(f"Найдено {len(key_params)} ключевых параметров")
        return key_params

    def save(self, output_path: str):
        """Сохранить результаты в JSON"""
        output = {
            'total_params': len(self.input_params),
            'formula_cells': len(self.formula_cells),
            'value_cells': len(self.value_cells),
            'parameters': self.input_params,
            'key_parameters': self.get_key_params()
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        log.info(f"Результаты сохранены в {output_path}")


def main():
    """Тестовый запуск"""
    base_path = Path(__file__).parent.parent

    excel_path = base_path / "data" / "Финмодель JOIS.xlsx"
    structure_path = base_path / "data" / "excel_structure.json"
    output_path = base_path / "data" / "input_parameters.json"

    print("\n" + "=" * 80)
    print("INPUT PARAMETER IDENTIFIER - STAGE 5")
    print("=" * 80)

    # Создать identifier
    identifier = InputParameterIdentifier(
        str(excel_path),
        str(structure_path)
    )

    # Идентифицировать параметры
    params = identifier.identify()

    # Получить ключевые параметры
    key_params = identifier.get_key_params()

    # Сохранить
    identifier.save(str(output_path))

    print("\n" + "=" * 80)
    print("RESULTS")
    print("=" * 80)

    print(f"\nTotal parameters: {len(params)}")
    print(f"Formula cells: {len(identifier.formula_cells)}")
    print(f"Value cells: {len(identifier.value_cells)}")
    print(f"Key parameters: {len(key_params)}")

    print("\nKey parameters (first 10):")
    for i, (cell_ref, param) in enumerate(list(key_params.items())[:10]):
        print(f"  {cell_ref}: {param['name']} = {param['value']}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

