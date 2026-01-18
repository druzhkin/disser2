"""
Formula Parser V3 - Final Fix
Исправлены все критичные баги: IF, ==/=, проценты, операторы
"""

import re
from typing import List, Tuple
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.WARNING)
log = logging.getLogger("formula_parser_v3")


@dataclass
class ParsedFormula:
    """Распознанная формула"""
    original: str
    formula_type: str
    cell_refs: List[str]
    range_refs: List[Tuple[str, str]]
    constants: List[any]
    python_code: str


class FormulaParserV3:
    """Финальная версия парсера Excel формул → Python"""

    def __init__(self):
        self.cell_ref_pattern = re.compile(r'\$?([A-Z]+)\$?(\d+)')
        self.range_pattern = re.compile(r'([A-Z]+\d+):([A-Z]+\d+)')

    def parse(self, formula: str, cell_ref: str = "") -> ParsedFormula:
        """Парсить Excel формулу"""
        original = formula

        if formula.startswith('='):
            formula = formula[1:]

        formula_type = self._detect_formula_type(formula)
        cell_refs = self._extract_cell_refs(formula)
        range_refs = self._extract_ranges(formula)
        constants = []

        # Главная конвертация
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
        """Определить тип"""
        f = formula.upper()
        if 'IRR(' in f: return 'IRR'
        if 'NPV(' in f: return 'NPV'
        if 'SUM(' in f: return 'SUM'
        if 'IF(' in f: return 'IF'
        return 'ARITHMETIC'

    def _extract_cell_refs(self, formula: str) -> List[str]:
        """Извлечь ссылки на ячейки"""
        formula_no_ranges = self.range_pattern.sub('', formula)
        matches = self.cell_ref_pattern.findall(formula_no_ranges)
        return list(set([f"{col}{row}" for col, row in matches]))

    def _extract_ranges(self, formula: str) -> List[Tuple[str, str]]:
        """Извлечь диапазоны"""
        return self.range_pattern.findall(formula)

    def _convert_to_python(self, formula: str) -> str:
        """Главный метод конвертации"""

        # 1. Убрать $
        formula = formula.replace('$', '')

        # 2. Проценты (50% → 0.5)
        formula = re.sub(r'(\d+\.?\d*)%', lambda m: str(float(m.group(1)) / 100), formula)

        # 3. Операторы (ВАЖНО: <> ПЕРЕД замены =)
        formula = formula.replace('<>', '!=')  # СНАЧАЛА
        formula = formula.replace('^', '**')

        # 4. ВРЕМЕННАЯ ЗАМЕНА = → __EQ__ (чтобы не путать с присваиванием)
        # Но защитить != от замены
        formula = formula.replace('!=', '__NE__')  # Защита
        formula = self._protect_equals(formula)    # = → __EQ__
        formula = formula.replace('__NE__', '!=')  # Восстановить !=

        # 5. IRR
        formula = re.sub(
            r'IRR\(([^,]+),\s*([^)]+)\)',
            lambda m: self._convert_irr(m.group(1), m.group(2)),
            formula,
            flags=re.IGNORECASE
        )

        # 6. NPV
        formula = re.sub(
            r'NPV\(([^,]+),\s*([^)]+)\)',
            lambda m: self._convert_npv(m.group(1), m.group(2)),
            formula,
            flags=re.IGNORECASE
        )

        # 7. SUM
        formula = re.sub(
            r'SUM\(([^)]+)\)',
            lambda m: self._convert_sum(m.group(1)),
            formula,
            flags=re.IGNORECASE
        )

        # 8. IF (рекурсивно, от самых вложенных)
        formula = self._convert_all_ifs(formula)

        # 9. Заменить __EQ__ → ==
        formula = formula.replace('__EQ__', '==')

        # 10. Заменить ссылки на ячейки
        formula = self._replace_cell_refs(formula)

        return formula

    def _protect_equals(self, formula: str) -> str:
        """
        Заменить = на __EQ__ везде
        НЕ защищать IF - мы обработаем его позже
        """
        # Просто заменить все = на __EQ__
        return formula.replace('=', '__EQ__')

    def _find_closing_paren(self, text: str, start_pos: int) -> int:
        """Найти закрывающую скобку"""
        depth = 1
        for i in range(start_pos + 1, len(text)):
            if text[i] == '(':
                depth += 1
            elif text[i] == ')':
                depth -= 1
                if depth == 0:
                    return i
        return -1

    def _convert_irr(self, range_arg: str, guess: str) -> str:
        """IRR(range, guess) → npf.irr(get_range(...))"""
        if ':' in range_arg:
            start, end = range_arg.split(':')
            return f"npf.irr(get_range('{start}', '{end}'))"
        return f"npf.irr({range_arg})"

    def _convert_npv(self, rate: str, values: str) -> str:
        """NPV(rate, values) → npf.npv(...)"""
        # rate может содержать ячейки
        rate_converted = self._replace_cell_refs(rate)

        if ':' in values:
            start, end = values.split(':')
            values_converted = f"get_range('{start}', '{end}')"
        else:
            values_converted = self._replace_cell_refs(values)

        return f"npf.npv({rate_converted}, {values_converted})"

    def _convert_sum(self, content: str) -> str:
        """SUM(...) → sum(get_range(...))"""
        if ':' in content:
            start, end = content.split(':')
            return f"sum(get_range('{start}', '{end}'))"
        else:
            cells = [c.strip() for c in content.split(',')]
            cells_code = ', '.join([f"get_cell('{c}')" for c in cells])
            return f"sum([{cells_code}])"

    def _convert_all_ifs(self, formula: str) -> str:
        """
        Конвертировать ВСЕ IF в тернарные операторы
        Обрабатывать от самых вложенных к внешним
        """
        max_iterations = 20

        for iteration in range(max_iterations):
            # Найти самый вложенный IF
            match = self._find_innermost_if(formula)

            if not match:
                # Больше нет IF
                break

            start, end, if_content = match

            # Конвертировать этот IF
            converted = self._convert_single_if(if_content)

            # Заменить в формуле
            formula = formula[:start] + converted + formula[end:]

        return formula

    def _find_innermost_if(self, formula: str) -> Tuple[int, int, str]:
        """
        Найти самый вложенный IF
        Возвращает (start_pos, end_pos, content)
        """
        # Ищем все IF(
        pattern = re.compile(r'IF\(', re.IGNORECASE)

        matches = []
        for match in pattern.finditer(formula):
            start = match.start()
            paren_start = match.end() - 1

            # Найти закрывающую скобку
            end_paren = self._find_closing_paren(formula, paren_start)

            if end_paren != -1:
                content = formula[match.end():end_paren]
                matches.append((start, end_paren + 1, content))

        if not matches:
            return None

        # Вернуть последний (самый вложенный)
        return matches[-1]

    def _convert_single_if(self, content: str) -> str:
        """
        Конвертировать один IF
        IF(condition, true_val, false_val) → (true_val if condition else false_val)
        """
        # Разбить на 3 части по запятым (с учетом вложенных скобок)
        parts = self._split_by_comma(content)

        if len(parts) != 3:
            log.warning(f"Cannot parse IF with {len(parts)} parts: {content}")
            return f"IF({content})"

        condition, true_val, false_val = [p.strip() for p in parts]

        # ВАЖНО: Заменить __EQ__ на == в condition (но не в true_val/false_val)
        # Это нужно сделать здесь, т.к. _protect_equals() защитил IF от замены
        condition = condition.replace('__EQ__', '==')

        # Обернуть в скобки для безопасности
        return f"({true_val} if {condition} else {false_val})"

    def _split_by_comma(self, text: str) -> List[str]:
        """
        Разбить по запятым, учитывая вложенные скобки
        """
        parts = []
        current = ""
        depth = 0

        for char in text:
            if char == ',' and depth == 0:
                parts.append(current)
                current = ""
            else:
                if char == '(':
                    depth += 1
                elif char == ')':
                    depth -= 1
                current += char

        if current:
            parts.append(current)

        return parts

    def _replace_cell_refs(self, text: str) -> str:
        """
        Заменить ссылки на ячейки на get_cell('...')
        Не трогать уже обработанные части
        """
        if not text:
            return text

        # Защитить уже обработанные функции
        protected_funcs = ['get_range', 'get_cell', 'npf.irr', 'npf.npv', 'sum']
        protected_zones = []

        for func in protected_funcs:
            for match in re.finditer(re.escape(func) + r'\([^)]*\)', text):
                protected_zones.append((match.start(), match.end()))

        # Заменить ссылки на ячейки
        result = []
        pos = 0

        for match in self.cell_ref_pattern.finditer(text):
            start, end = match.span()

            # Проверить защищенные зоны
            if any(z_start <= start < z_end for z_start, z_end in protected_zones):
                continue

            # Добавить часть до match
            if pos < start:
                result.append(text[pos:start])

            # Добавить get_cell(...)
            col, row = match.groups()
            result.append(f"get_cell('{col}{row}')")

            pos = end

        # Добавить остаток
        if pos < len(text):
            result.append(text[pos:])

        return ''.join(result) if result else text


def main():
    """Тест V3"""
    parser = FormulaParserV3()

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
    print("FORMULA PARSER V3 - FINAL TEST")
    print("=" * 80)

    for formula in test_formulas:
        print(f"\nOriginal: {formula}")
        parsed = parser.parse(formula)
        print(f"Python:   {parsed.python_code}")

        # Проверить синтаксис
        try:
            compile(parsed.python_code, '<string>', 'eval')
            print("Syntax:   OK")
        except SyntaxError as e:
            print(f"Syntax:   ERROR - {e}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

