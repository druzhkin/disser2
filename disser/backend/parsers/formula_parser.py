"""
Formula Parser - Stage 2
Преобразует Excel формулы в Python функции
"""

import re
import ast
from typing import Dict, List, Any, Callable, Optional, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("formula_parser")


@dataclass
class ParsedFormula:
    """Распознанная формула"""
    original: str
    formula_type: str  # SUM, IRR, NPV, IF, ARITHMETIC, OTHER
    cell_refs: List[str]  # Ссылки на ячейки (L180, G384)
    range_refs: List[Tuple[str, str]]  # Диапазоны (L379:CS379)
    constants: List[Any]  # Константы (1, 0.01)
    python_code: str  # Python код


class FormulaParser:
    """Парсер Excel формул → Python"""

    def __init__(self):
        # Паттерны для распознавания
        self.cell_ref_pattern = re.compile(r'\$?([A-Z]+)\$?(\d+)')
        self.range_pattern = re.compile(r'([A-Z]+\d+):([A-Z]+\d+)')
        self.function_pattern = re.compile(r'([A-Z]+)\(')

    def parse(self, formula: str, cell_ref: str = "") -> ParsedFormula:
        """
        Парсить Excel формулу

        Args:
            formula: Excel формула (например, "=SUM(L180:CS180)")
            cell_ref: Ссылка на ячейку (например, "G180")

        Returns:
            ParsedFormula объект
        """
        # Убрать знак "="
        if formula.startswith('='):
            formula = formula[1:]

        # Определить тип формулы
        formula_type = self._detect_formula_type(formula)

        # Извлечь ссылки на ячейки
        cell_refs = self._extract_cell_refs(formula)

        # Извлечь диапазоны
        range_refs = self._extract_ranges(formula)

        # Извлечь константы
        constants = self._extract_constants(formula)

        # Преобразовать в Python
        python_code = self._convert_to_python(formula, formula_type, cell_ref)

        return ParsedFormula(
            original=formula,
            formula_type=formula_type,
            cell_refs=cell_refs,
            range_refs=range_refs,
            constants=constants,
            python_code=python_code
        )

    def _detect_formula_type(self, formula: str) -> str:
        """Определить тип формулы"""
        formula_upper = formula.upper()

        if 'SUM(' in formula_upper:
            return 'SUM'
        elif 'IRR(' in formula_upper:
            return 'IRR'
        elif 'NPV(' in formula_upper:
            return 'NPV'
        elif 'IF(' in formula_upper:
            return 'IF'
        elif any(op in formula for op in ['+', '-', '*', '/', '^']):
            return 'ARITHMETIC'
        else:
            return 'OTHER'

    def _extract_cell_refs(self, formula: str) -> List[str]:
        """Извлечь ссылки на отдельные ячейки (не диапазоны)"""
        # Сначала удалить диапазоны, чтобы не путать
        formula_no_ranges = self.range_pattern.sub('', formula)

        # Найти все ссылки на ячейки
        matches = self.cell_ref_pattern.findall(formula_no_ranges)

        # Преобразовать в строки (col + row)
        cell_refs = [f"{col}{row}" for col, row in matches]

        return list(set(cell_refs))  # Уникальные

    def _extract_ranges(self, formula: str) -> List[Tuple[str, str]]:
        """Извлечь диапазоны (L379:CS379)"""
        matches = self.range_pattern.findall(formula)
        return matches

    def _extract_constants(self, formula: str) -> List[Any]:
        """Извлечь числовые константы"""
        # Удалить ячейки и функции
        temp = self.cell_ref_pattern.sub('', formula)
        temp = self.function_pattern.sub('', temp)

        # Найти числа
        number_pattern = re.compile(r'\b(\d+\.?\d*%?)\b')
        matches = number_pattern.findall(temp)

        constants = []
        for match in matches:
            if '%' in match:
                # Процент → десятичная дробь
                constants.append(float(match.replace('%', '')) / 100)
            else:
                try:
                    constants.append(float(match))
                except ValueError:
                    pass

        return constants

    def _convert_to_python(self, formula: str, formula_type: str, cell_ref: str) -> str:
        """Преобразовать Excel формулу в Python код"""

        if formula_type == 'SUM':
            return self._convert_sum(formula)
        elif formula_type == 'IRR':
            return self._convert_irr(formula)
        elif formula_type == 'NPV':
            return self._convert_npv(formula)
        elif formula_type == 'IF':
            return self._convert_if(formula)
        elif formula_type == 'ARITHMETIC':
            return self._convert_arithmetic(formula)
        else:
            # Пока просто вернуть комментарий
            return f"# TODO: Parse complex formula: {formula}"

    def _convert_sum(self, formula: str) -> str:
        """
        Преобразовать SUM

        Примеры:
        - SUM(L180:CS180) → sum(get_range('L180', 'CS180'))
        - SUM(L182:L184)+L203 → sum(get_range('L182', 'L184')) + get_cell('L203')
        """
        # Найти все SUM(...)
        sum_pattern = re.compile(r'SUM\(([^)]+)\)', re.IGNORECASE)

        def replace_sum(match):
            content = match.group(1)
            # Если это диапазон
            if ':' in content:
                start, end = content.split(':')
                return f"sum(get_range('{start}', '{end}'))"
            else:
                # Если это список ячеек
                cells = [c.strip() for c in content.split(',')]
                cells_code = ', '.join([f'get_cell("{c}")' for c in cells])
                return f"sum([{cells_code}])"

        result = sum_pattern.sub(replace_sum, formula)

        # Заменить оставшиеся ссылки на ячейки
        result = self._replace_cell_refs(result)

        return result

    def _convert_irr(self, formula: str) -> str:
        """
        Преобразовать IRR

        Пример:
        - (1+IRR(L379:CS379,1%))^4-1 → (1 + np.irr(get_range('L379', 'CS379')))**4 - 1
        """
        # IRR(range, guess)
        irr_pattern = re.compile(r'IRR\(([^,]+),\s*([^)]+)\)', re.IGNORECASE)

        def replace_irr(match):
            range_str = match.group(1)
            guess = match.group(2)

            if ':' in range_str:
                start, end = range_str.split(':')
                return f"np.irr(get_range('{start}', '{end}'))"
            else:
                return f"np.irr({range_str})"

        result = irr_pattern.sub(replace_irr, formula)

        # Заменить ^ на **
        result = result.replace('^', '**')

        # Заменить ссылки на ячейки
        result = self._replace_cell_refs(result)

        return result

    def _convert_npv(self, formula: str) -> str:
        """
        Преобразовать NPV

        Пример:
        - NPV(((1+G384)^(1/4)-1),L379:CS379) → np.npv(((1+get_cell('G384'))**(1/4)-1), get_range('L379', 'CS379'))
        """
        # NPV(rate, values)
        npv_pattern = re.compile(r'NPV\(([^,]+),\s*([^)]+)\)', re.IGNORECASE)

        def replace_npv(match):
            rate = match.group(1)
            values = match.group(2)

            # Преобразовать rate
            rate = self._replace_cell_refs(rate)
            rate = rate.replace('^', '**')

            # Преобразовать values
            if ':' in values:
                start, end = values.split(':')
                values = f"get_range('{start}', '{end}')"

            return f"np.npv({rate}, {values})"

        result = npv_pattern.sub(replace_npv, formula)

        return result

    def _convert_if(self, formula: str) -> str:
        """
        Преобразовать IF

        Пример:
        - IF(L$11=$G$111+$G$112,L175,0) → get_cell('L175') if get_cell('L11') == get_cell('G111') + get_cell('G112') else 0
        """
        # IF(condition, true_val, false_val)
        if_pattern = re.compile(r'IF\(([^,]+),\s*([^,]+),\s*([^)]+)\)', re.IGNORECASE)

        def replace_if(match):
            condition = match.group(1).strip()
            true_val = match.group(2).strip()
            false_val = match.group(3).strip()

            # Преобразовать условие
            condition = self._replace_cell_refs(condition)
            condition = condition.replace('=', '==')

            # Преобразовать значения
            true_val = self._replace_cell_refs(true_val)
            false_val = self._replace_cell_refs(false_val)

            return f"{true_val} if {condition} else {false_val}"

        result = if_pattern.sub(replace_if, formula)

        return result

    def _convert_arithmetic(self, formula: str) -> str:
        """
        Преобразовать арифметические выражения

        Пример:
        - L368+L370+L371+L372 → get_cell('L368') + get_cell('L370') + get_cell('L371') + get_cell('L372')
        """
        result = self._replace_cell_refs(formula)
        result = result.replace('^', '**')
        return result

    def _replace_cell_refs(self, text: str) -> str:
        """Заменить ссылки на ячейки на get_cell('...')"""
        # Убрать знаки $
        text = text.replace('$', '')

        # Не заменять внутри get_range() и get_cell()
        # Разбить на части по get_range( и get_cell(
        parts = []
        current = text

        # Пропустить уже обработанные части
        while current:
            # Найти следующий get_range( или get_cell(
            idx_range = current.find('get_range(')
            idx_cell = current.find('get_cell(')

            if idx_range == -1 and idx_cell == -1:
                # Нет больше обработанных частей
                parts.append(('process', current))
                break

            # Найти ближайший
            if idx_range != -1 and (idx_cell == -1 or idx_range < idx_cell):
                # get_range() ближе
                if idx_range > 0:
                    parts.append(('process', current[:idx_range]))

                # Найти закрывающую скобку
                end_idx = current.find(')', idx_range)
                parts.append(('skip', current[idx_range:end_idx+1]))
                current = current[end_idx+1:]
            else:
                # get_cell() ближе
                if idx_cell > 0:
                    parts.append(('process', current[:idx_cell]))

                # Найти закрывающую скобку
                end_idx = current.find(')', idx_cell)
                parts.append(('skip', current[idx_cell:end_idx+1]))
                current = current[end_idx+1:]

        # Обработать части
        result_parts = []
        for part_type, part_text in parts:
            if part_type == 'process':
                # Заменить ссылки на ячейки
                def replace_ref(match):
                    col = match.group(1)
                    row = match.group(2)
                    return f"get_cell('{col}{row}')"

                processed = self.cell_ref_pattern.sub(replace_ref, part_text)
                result_parts.append(processed)
            else:
                # Оставить как есть
                result_parts.append(part_text)

        return ''.join(result_parts)


def main():
    """Тестовый запуск парсера"""
    parser = FormulaParser()

    test_formulas = [
        ("=SUM(L379:CS379)", "G379"),
        ("=(1+IRR(L379:CS379,1%))^4-1", "G380"),
        ("=NPV(((1+G384)^(1/4)-1),L379:CS379)", "G383"),
        ("=(G379+G320 - G302)/(+G320 - G302)", "G399"),
        ("=SUM(L180:CS180)", "G180"),
        ("=SUM(L182:L184)+L203+SUM(L220:L226) + L186 + L191 + L194", "L180"),
        ("=IF(L$11=$G$111+$G$112+$G$114+1,$G175,0)", "L175"),
        ("=L368+L370+L371+L372", "L379"),
    ]

    print("\n" + "=" * 80)
    print("FORMULA PARSER - TEST")
    print("=" * 80)

    for formula, cell_ref in test_formulas:
        print(f"\n{cell_ref}: {formula}")
        parsed = parser.parse(formula, cell_ref)
        print(f"  Type: {parsed.formula_type}")
        print(f"  Cell refs: {parsed.cell_refs}")
        print(f"  Range refs: {parsed.range_refs}")
        print(f"  Constants: {parsed.constants}")
        print(f"  Python: {parsed.python_code}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

