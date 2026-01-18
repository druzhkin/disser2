"""
Formula Parser V2 - Improved
Исправлены критичные баги парсинга IF, IRR, NPV, проценты, операторы сравнения
"""

import re
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.WARNING)
log = logging.getLogger("formula_parser_v2")


@dataclass
class ParsedFormula:
    """Распознанная формула"""
    original: str
    formula_type: str
    cell_refs: List[str]
    range_refs: List[Tuple[str, str]]
    constants: List[Any]
    python_code: str


class FormulaParserV2:
    """Улучшенный парсер Excel формул → Python"""

    def __init__(self):
        self.cell_ref_pattern = re.compile(r'\$?([A-Z]+)\$?(\d+)')
        self.range_pattern = re.compile(r'([A-Z]+\d+):([A-Z]+\d+)')

    def parse(self, formula: str, cell_ref: str = "") -> ParsedFormula:
        """Парсить Excel формулу"""
        original = formula

        # Убрать знак "="
        if formula.startswith('='):
            formula = formula[1:]

        # Определить тип
        formula_type = self._detect_formula_type(formula)

        # Извлечь метаданные
        cell_refs = self._extract_cell_refs(formula)
        range_refs = self._extract_ranges(formula)
        constants = self._extract_constants(formula)

        # Преобразовать в Python
        python_code = self._convert_to_python(formula)

        return ParsedFormula(
            original=original,
            formula_type=formula_type,
            cell_refs=cell_refs,
            range_refs=range_refs,
            constants=constants,
            python_code=python_code
        )

    def _detect_formula_type(self, formula: str) -> str:
        """Определить тип формулы"""
        formula_upper = formula.upper()

        if 'IRR(' in formula_upper:
            return 'IRR'
        elif 'NPV(' in formula_upper:
            return 'NPV'
        elif 'SUM(' in formula_upper:
            return 'SUM'
        elif 'IF(' in formula_upper:
            return 'IF'
        elif any(op in formula for op in ['+', '-', '*', '/', '^']):
            return 'ARITHMETIC'
        else:
            return 'SIMPLE'

    def _extract_cell_refs(self, formula: str) -> List[str]:
        """Извлечь ссылки на ячейки (без диапазонов)"""
        formula_no_ranges = self.range_pattern.sub('', formula)
        matches = self.cell_ref_pattern.findall(formula_no_ranges)
        cell_refs = [f"{col}{row}" for col, row in matches]
        return list(set(cell_refs))

    def _extract_ranges(self, formula: str) -> List[Tuple[str, str]]:
        """Извлечь диапазоны"""
        matches = self.range_pattern.findall(formula)
        return matches

    def _extract_constants(self, formula: str) -> List[Any]:
        """Извлечь числовые константы"""
        temp = self.cell_ref_pattern.sub('', formula)
        number_pattern = re.compile(r'\b(\d+\.?\d*%?)\b')
        matches = number_pattern.findall(temp)

        constants = []
        for match in matches:
            if '%' in match:
                constants.append(float(match.replace('%', '')) / 100)
            else:
                try:
                    constants.append(float(match))
                except ValueError:
                    pass

        return constants

    def _convert_to_python(self, formula: str) -> str:
        """Главный метод конвертации"""

        # 1. Убрать $
        formula = formula.replace('$', '')

        # 2. Заменить проценты (50% → 0.5)
        formula = re.sub(r'(\d+\.?\d*)%', lambda m: str(float(m.group(1)) / 100), formula)

        # 3. Заменить операторы сравнения (<> → !=)
        formula = formula.replace('<>', '!=')

        # 4. Заменить ^ на **
        formula = formula.replace('^', '**')

        # 5. IRR → npf.irr
        formula = re.sub(
            r'IRR\(([^,]+),\s*([^)]+)\)',
            lambda m: f"npf.irr(get_range('{m.group(1).split(':')[0]}', '{m.group(1).split(':')[1]}'))" if ':' in m.group(1) else f"npf.irr({m.group(1)})",
            formula,
            flags=re.IGNORECASE
        )

        # 6. NPV → npf.npv
        formula = re.sub(
            r'NPV\(([^,]+),\s*([^)]+)\)',
            lambda m: self._convert_npv_call(m.group(1), m.group(2)),
            formula,
            flags=re.IGNORECASE
        )

        # 7. SUM → sum(get_range(...))
        formula = re.sub(
            r'SUM\(([^)]+)\)',
            lambda m: self._convert_sum_call(m.group(1)),
            formula,
            flags=re.IGNORECASE
        )

        # 8. IF → тернарный оператор (самый сложный)
        formula = self._convert_if_recursive(formula)

        # 9. Заменить ссылки на ячейки
        formula = self._replace_cell_refs(formula)

        return formula

    def _convert_npv_call(self, rate: str, values: str) -> str:
        """Конвертировать NPV(rate, values)"""
        # Обработать rate (может содержать ячейки и ^)
        rate_converted = self._replace_cell_refs(rate)

        # Обработать values (обычно диапазон)
        if ':' in values:
            start, end = values.split(':')
            values_converted = f"get_range('{start}', '{end}')"
        else:
            values_converted = self._replace_cell_refs(values)

        return f"npf.npv({rate_converted}, {values_converted})"

    def _convert_sum_call(self, content: str) -> str:
        """Конвертировать SUM(content)"""
        if ':' in content:
            # Диапазон
            start, end = content.split(':')
            return f"sum(get_range('{start}', '{end}'))"
        else:
            # Список ячеек
            cells = [c.strip() for c in content.split(',')]
            cells_code = ', '.join([f"get_cell('{c}')" for c in cells])
            return f"sum([{cells_code}])"

    def _convert_if_recursive(self, formula: str) -> str:
        """
        Конвертировать IF(...) в тернарный оператор
        Важно: обрабатывать вложенные IF
        """
        # Найти IF(...) снаружи вовнутрь
        pattern = re.compile(r'IF\(([^()]+(?:\([^()]*\))*[^()]*)\)', re.IGNORECASE)

        def replace_if(match):
            content = match.group(1)

            # Разбить на condition, true_val, false_val
            # Учесть, что внутри могут быть скобки
            parts = self._split_if_args(content)

            if len(parts) != 3:
                log.warning(f"Cannot parse IF: {content}")
                return match.group(0)

            condition, true_val, false_val = parts

            # Преобразовать condition
            # Заменить = на == ТОЛЬКО если это не != или == уже
            condition = re.sub(r'(?<![!=<>])=(?!=)', '==', condition)

            return f"({true_val} if {condition} else {false_val})"

        # Повторять пока есть IF
        max_iterations = 10
        for _ in range(max_iterations):
            new_formula = pattern.sub(replace_if, formula)
            if new_formula == formula:
                break
            formula = new_formula

        return formula

    def _split_if_args(self, content: str) -> List[str]:
        """
        Разбить аргументы IF на части по запятым
        Учесть вложенные скобки
        """
        parts = []
        current = ""
        depth = 0

        for char in content:
            if char == ',' and depth == 0:
                parts.append(current.strip())
                current = ""
            else:
                if char == '(':
                    depth += 1
                elif char == ')':
                    depth -= 1
                current += char

        if current:
            parts.append(current.strip())

        return parts

    def _replace_cell_refs(self, text: str) -> str:
        """
        Заменить ссылки на ячейки на get_cell('...')
        НЕ трогать то, что уже в get_range() или get_cell()
        """
        # Не обрабатывать пустые строки
        if not text:
            return text

        # Защитить уже обработанные части
        protected = []

        # Найти все get_range(...) и get_cell(...)
        for pattern in [r'get_range\([^)]+\)', r'get_cell\([^)]+\)', r'npf\.\w+\([^)]+\)']:
            for match in re.finditer(pattern, text):
                protected.append((match.start(), match.end()))

        # Разбить текст на части
        result = []
        pos = 0

        for cell_match in self.cell_ref_pattern.finditer(text):
            start, end = cell_match.span()

            # Проверить, не внутри ли защищенной зоны
            is_protected = any(p_start <= start < p_end for p_start, p_end in protected)

            if is_protected:
                continue

            # Добавить часть до match
            if pos < start:
                result.append(text[pos:start])

            # Добавить get_cell(...)
            col, row = cell_match.groups()
            result.append(f"get_cell('{col}{row}')")

            pos = end

        # Добавить остаток
        if pos < len(text):
            result.append(text[pos:])

        return ''.join(result) if result else text


def main():
    """Тест парсера V2"""
    parser = FormulaParserV2()

    test_formulas = [
        "=SUM(L379:CS379)",
        "=(1+IRR(L379:CS379,1%))^4-1",
        "=NPV(((1+G384)^(1/4)-1),L379:CS379)",
        "=IF(L11=G111+G112+G114+1,SUM(K243:K243),0)",
        "=-F372*IF((L376+L377)<0,0,(L376+L377))",
        "=IF(M172<>0,F249*M172,0)",
        "=F232*50% * G47 * (L11=J253) *0",
        "=-H182*(L11=J182)",
        "=L180*1+(IF(L11=G111+G112+G114+1,SUM(K243:K243),0)+IF(L11>G111+G112+G114,L228,0))+L253",
    ]

    print("\n" + "=" * 80)
    print("FORMULA PARSER V2 - TEST")
    print("=" * 80)

    for formula in test_formulas:
        print(f"\nOriginal: {formula}")
        parsed = parser.parse(formula)
        print(f"Type:     {parsed.formula_type}")
        print(f"Python:   {parsed.python_code}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

