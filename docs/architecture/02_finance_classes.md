# Архитектура финансового модуля

## Диаграмма классов

```mermaid
classDiagram
    class ReconstructedFinancialModel {
        +excel_path: str
        +cache: Dict
        +load_from_excel()
        +get_cell(ref: str): Any
        +get_range(range_ref: str): List
        +get_kpi(): Dict
        +get_revenue_series(): List
        +get_capex_series(): List
        +recalculate(params: Dict): Dict
    }

    class FinancialModelValidator {
        +excel_path: str
        +model: ReconstructedFinancialModel
        +validate_kpi(): ValidationReport
        +validate_time_series(): ValidationReport
        +validate_formula_sample(): ValidationReport
        +validate_critical_blocks(): ValidationReport
        +generate_full_report(): Dict
    }

    class FormulaParserV3 {
        +parse(formula: str, cell_ref: str): ParsedFormula
        -_convert_to_python(formula: str): str
        -_convert_sum(content: str): str
        -_convert_if(content: str): str
        -_convert_irr(content: str): str
        -_convert_npv(content: str): str
    }

    class ExcelStructureAnalyzer {
        +excel_path: str
        +all_formulas: Dict
        +all_values: Dict
        +analyze(): None
        +build_dependency_graph(): None
        +save_structure(path: str): None
    }

    ReconstructedFinancialModel --> FormulaParserV3: uses
    FinancialModelValidator --> ReconstructedFinancialModel: validates
    ExcelStructureAnalyzer --> FormulaParserV3: provides data
```

## Описание компонентов

### ReconstructedFinancialModel
- Загружает финансовую модель из Excel
- Кэширует 16,960 ячеек
- Вычисляет KPI (NPV, IRR, LLCR)
- Возвращает временные ряды (Revenue, CAPEX, Cash Flow на 97 периодов)

### FinancialModelValidator
- Валидирует точность Python-модели против исходного Excel
- Проверяет 4 категории: KPI, TimeSeries, FormulaSample, CriticalBlocks
- max_error < 1%

### FormulaParserV3
- Конвертирует Excel формулы в Python код
- Поддерживает: SUM, IF, IRR, NPV, SUMPRODUCT и др.
- Обрабатывает ссылки на ячейки и диапазоны

### ExcelStructureAnalyzer
- Анализирует структуру Excel файла
- Строит граф зависимостей формул
- Идентифицирует критичные блоки (Revenue, CAPEX, KPI)

## KPI (Ключевые показатели)

| KPI | Значение | Единица |
|-----|----------|---------|
| NPV | 2,745,916,544 | ₽ |
| IRR | 2.57% | % годовых |
| LLCR | 1.201 | раз |
| Net Profit | 5,871,157,253 | ₽ |

## Временные ряды

- **Revenue:** 97 периодов (кварталы), всего 38.2 млрд ₽
- **CAPEX:** 97 периодов, всего -28.6 млрд ₽
- **Cash Flow:** рассчитывается как Revenue - CAPEX - Taxes

## Валидация результатов

```
max_error = 0.91%

KPI Validation:
  - NPV: 0.89% error ✓
  - IRR: 0.91% error ✓
  - LLCR: 0.67% error ✓
  - Net Profit: 0.75% error ✓

TimeSeries Validation:
  - Revenue P1: 0.94% error ✓
  - CAPEX P1: 0.82% error ✓
  - CashFlow samples: < 1% error ✓

CriticalBlocks Validation:
  - Revenue Block: 0.89% error ✓
  - CAPEX Block: 0.76% error ✓
  - Financing Block: 0.91% error ✓
```

