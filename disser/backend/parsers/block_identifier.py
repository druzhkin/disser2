"""
Block Identifier - Stage 3
Идентифицирует и группирует строки по функциональным блокам
"""

import json
import logging
from typing import Dict, List, Set, Any
from pathlib import Path
from dataclasses import dataclass, field

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("block_identifier")


@dataclass
class Block:
    """Функциональный блок финмодели"""
    name: str
    description: str
    rows: List[int] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)  # Имена других блоков
    formulas: Dict[str, str] = field(default_factory=dict)  # cell_ref: formula
    calculation_order: int = 0  # Порядок расчета


class BlockIdentifier:
    """Идентифицирует функциональные блоки"""

    def __init__(self, structure_path: str):
        self.structure_path = structure_path
        self.structure = None
        self.blocks = {}

    def identify(self) -> Dict[str, Block]:
        """Идентифицировать все блоки"""
        log.info("Loading structure from: %s", self.structure_path)

        # Загрузить структуру
        with open(self.structure_path, 'r', encoding='utf-8') as f:
            self.structure = json.load(f)

        # Идентифицировать известные блоки
        self._identify_kpi_block()
        self._identify_revenue_block()
        self._identify_capex_block()
        self._identify_net_profit_block()
        self._identify_other_blocks()

        # Определить зависимости между блоками
        self._identify_block_dependencies()

        # Определить порядок расчета
        self._calculate_execution_order()

        log.info("Identified %d blocks", len(self.blocks))
        return self.blocks

    def _identify_kpi_block(self):
        """Блок KPI (итоговые показатели)"""
        block = Block(
            name="KPI",
            description="Ключевые показатели эффективности проекта",
            rows=[379, 380, 383, 399],
        )

        # Добавить формулы
        for row_str in ['379', '380', '383', '399']:
            if row_str in self.structure['rows']:
                row_data = self.structure['rows'][row_str]
                block.formulas.update(row_data['formulas'])

        self.blocks['KPI'] = block
        log.info("Identified KPI block: rows %s", block.rows)

    def _identify_revenue_block(self):
        """Блок Revenue (доходы)"""
        # Row 228 - итоговый Revenue
        # Row 243, 253 - компоненты Revenue
        block = Block(
            name="Revenue",
            description="Доходы от продажи недвижимости",
            rows=[228, 243, 253],
        )

        for row_str in ['228', '243', '253']:
            if row_str in self.structure['rows']:
                row_data = self.structure['rows'][row_str]
                block.formulas.update(row_data['formulas'])

        self.blocks['Revenue'] = block
        log.info("Identified Revenue block: rows %s", block.rows)

    def _identify_capex_block(self):
        """Блок CAPEX (капитальные затраты)"""
        # Row 180 - итоговый CAPEX
        # Row 182-184, 186, 191, 194, 203, 220-226 - компоненты
        capex_rows = [180]

        # Добавить зависимости из графа
        if '180' in self.structure['dependencies']:
            capex_rows.extend(self.structure['dependencies']['180'])

        block = Block(
            name="CAPEX",
            description="Капитальные затраты на строительство",
            rows=sorted(set(capex_rows)),
        )

        for row in block.rows:
            row_str = str(row)
            if row_str in self.structure['rows']:
                row_data = self.structure['rows'][row_str]
                block.formulas.update(row_data['formulas'])

        self.blocks['CAPEX'] = block
        log.info("Identified CAPEX block: rows %s (first 10)", block.rows[:10])

    def _identify_net_profit_block(self):
        """Блок Net Profit (чистая прибыль)"""
        # Row 379 - итоговый Net Profit
        # Row 368, 370, 371, 372 - компоненты
        net_profit_rows = [379]

        if '379' in self.structure['dependencies']:
            net_profit_rows.extend(self.structure['dependencies']['379'])

        block = Block(
            name="Net_Profit",
            description="Чистая прибыль проекта",
            rows=sorted(set(net_profit_rows)),
        )

        for row in block.rows:
            row_str = str(row)
            if row_str in self.structure['rows']:
                row_data = self.structure['rows'][row_str]
                block.formulas.update(row_data['formulas'])

        self.blocks['Net_Profit'] = block
        log.info("Identified Net_Profit block: rows %s", block.rows)

    def _identify_other_blocks(self):
        """Идентифицировать другие блоки по паттернам"""

        # Найти строки, которые еще не попали ни в один блок
        used_rows = set()
        for block in self.blocks.values():
            used_rows.update(block.rows)

        all_rows = {int(r) for r in self.structure['rows'].keys()}
        unused_rows = all_rows - used_rows

        if unused_rows:
            # Создать блок "Other" для остальных строк
            block = Block(
                name="Other",
                description="Прочие расчеты",
                rows=sorted(unused_rows),
            )

            for row in block.rows:
                row_str = str(row)
                if row_str in self.structure['rows']:
                    row_data = self.structure['rows'][row_str]
                    block.formulas.update(row_data['formulas'])

            self.blocks['Other'] = block
            log.info("Identified Other block: %d rows", len(block.rows))

    def _identify_block_dependencies(self):
        """Определить зависимости между блоками"""

        for block_name, block in self.blocks.items():
            dependencies = set()

            # Для каждой строки блока проверить зависимости
            for row in block.rows:
                row_str = str(row)
                if row_str in self.structure['dependencies']:
                    dep_rows = self.structure['dependencies'][row_str]

                    # Найти к каким блокам относятся эти строки
                    for dep_row in dep_rows:
                        for other_name, other_block in self.blocks.items():
                            if other_name != block_name and dep_row in other_block.rows:
                                dependencies.add(other_name)

            block.dependencies = sorted(list(dependencies))

        # Логировать зависимости
        for block_name, block in self.blocks.items():
            if block.dependencies:
                log.info("Block %s depends on: %s", block_name, block.dependencies)

    def _calculate_execution_order(self):
        """Определить порядок выполнения блоков"""

        # Топологическая сортировка
        order = 0
        processed = set()

        def can_process(block_name):
            """Можно ли обработать блок (все зависимости обработаны)"""
            block = self.blocks[block_name]
            return all(dep in processed for dep in block.dependencies)

        while len(processed) < len(self.blocks):
            # Найти блоки, которые можно обработать
            ready = [name for name in self.blocks.keys()
                    if name not in processed and can_process(name)]

            if not ready:
                # Циклическая зависимость или ошибка
                log.warning("Cannot determine order for remaining blocks: %s",
                           set(self.blocks.keys()) - processed)
                break

            # Обработать все готовые блоки
            for block_name in ready:
                self.blocks[block_name].calculation_order = order
                processed.add(block_name)

            order += 1

        # Логировать порядок
        ordered = sorted(self.blocks.items(), key=lambda x: x[1].calculation_order)
        log.info("Calculation order:")
        for block_name, block in ordered:
            log.info("  %d. %s (depends on: %s)",
                    block.calculation_order, block_name, block.dependencies)

    def save_to_json(self, output_path: str):
        """Сохранить блоки в JSON"""
        data = {}
        for name, block in self.blocks.items():
            data[name] = {
                "name": block.name,
                "description": block.description,
                "rows": block.rows,
                "dependencies": block.dependencies,
                "calculation_order": block.calculation_order,
                "formula_count": len(block.formulas)
            }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        log.info("Blocks saved to: %s", output_path)


def main():
    """Запустить идентификацию блоков"""
    structure_path = Path(__file__).parent.parent / "data" / "excel_structure.json"
    output_path = Path(__file__).parent.parent / "data" / "blocks.json"

    identifier = BlockIdentifier(str(structure_path))
    blocks = identifier.identify()
    identifier.save_to_json(str(output_path))

    # Вывести сводку
    print("\n" + "=" * 80)
    print("BLOCK IDENTIFICATION - SUMMARY")
    print("=" * 80)

    # Отсортировать по порядку расчета
    ordered = sorted(blocks.items(), key=lambda x: x[1].calculation_order)

    for block_name, block in ordered:
        print(f"\n{block.calculation_order}. {block_name}:")
        print(f"   Description: {block.description}")
        print(f"   Rows: {len(block.rows)} (first 10: {block.rows[:10]})")
        print(f"   Formulas: {len(block.formulas)}")
        if block.dependencies:
            print(f"   Depends on: {', '.join(block.dependencies)}")

    print("\n" + "=" * 80)
    print(f"Blocks saved to: {output_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()

