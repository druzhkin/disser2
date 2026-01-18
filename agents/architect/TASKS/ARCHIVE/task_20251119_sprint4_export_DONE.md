# Task 2025-11-19: Sprint 4.2 — Экспорт результатов оптимизации

## Summary

Реализовать экспорт результатов оптимизации в Excel и PDF форматы для использования в диссертации и презентациях.

**Цель:** Предоставить возможность сохранения и печати результатов для защиты диссертации.

## Analysis

### Требования

**Форматы экспорта:**
1. **Excel (.xlsx)** — таблицы с данными
2. **PDF (.pdf)** — отчет с графиками и таблицами

**Содержимое экспорта:**
- Входные параметры (площадь, плотность, население)
- Базовый сценарий (все показатели)
- Оптимизированный сценарий (все показатели)
- Сравнительная таблица
- Улучшение F_соц (абсолютное и %)
- Алгоритм (итерации, ранги, коэффициенты)
- История итераций (таблица)
- График сходимости (в PDF)

---

## Actions

### 1. Создать модуль экспорта

#### 1.1. Создать `backend/modules/export/excel_exporter.py`

```python
from typing import Dict, Any
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from io import BytesIO

class ExcelExporter:
    """Экспорт результатов оптимизации в Excel."""

    def export(self, result: Dict[str, Any]) -> BytesIO:
        """
        Экспортировать результаты в Excel.

        Args:
            result: Результат оптимизации из BalanceOptimizer

        Returns:
            BytesIO с Excel файлом
        """
        wb = Workbook()

        # Лист 1: Входные параметры
        ws_params = wb.active
        ws_params.title = "Параметры"
        self._write_parameters(ws_params, result)

        # Лист 2: Сравнение сценариев
        ws_comparison = wb.create_sheet("Сравнение")
        self._write_comparison(ws_comparison, result)

        # Лист 3: История итераций
        ws_iterations = wb.create_sheet("Итерации")
        self._write_iterations(ws_iterations, result)

        # Лист 4: Алгоритм
        ws_algorithm = wb.create_sheet("Алгоритм")
        self._write_algorithm(ws_algorithm, result)

        # Сохранить в BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return output

    def _write_parameters(self, ws, result: Dict[str, Any]) -> None:
        """Записать входные параметры."""
        ws.append(["Параметр", "Значение"])
        ws.append(["Площадь участка (га)", result.get("land_area_ga")])
        ws.append(["Плотность застройки", result.get("density")])
        ws.append(["Количество жителей", result.get("population")])
        # Стилизация заголовка
        ws["A1"].font = Font(bold=True)
        ws["B1"].font = Font(bold=True)

    def _write_comparison(self, ws, result: Dict[str, Any]) -> None:
        """Записать сравнение сценариев."""
        base = result["base_scenario"]
        optimized = result["optimized_scenario"]

        # Заголовок
        ws.append(["Показатель", "Базовый", "Оптимизированный", "Изменение"])

        # F_соц
        ws.append([
            "F_соц",
            base["f_social"],
            optimized["f_social"],
            f"+{result['improvement']['percent']:.1f}%"
        ])

        # Площади
        for category in ["education", "medical", "sport", "retail", "jobs"]:
            base_val = base["areas"][category]
            opt_val = optimized["areas"][category]
            change = ((opt_val - base_val) / base_val * 100) if base_val > 0 else 0

            ws.append([
                category.capitalize(),
                f"{base_val:.0f} м²",
                f"{opt_val:.0f} м²",
                f"+{change:.1f}%"
            ])

        # Стилизация
        for cell in ws["1:1"]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")

    def _write_iterations(self, ws, result: Dict[str, Any]) -> None:
        """Записать историю итераций."""
        ws.append(["Итерация", "F_соц", "Площадь (м²)"])

        for step in result["iterations"]:
            ws.append([
                step["iteration"],
                step["f_social"],
                step["total_area"]
            ])

        # Стилизация
        for cell in ws["1:1"]:
            cell.font = Font(bold=True)

    def _write_algorithm(self, ws, result: Dict[str, Any]) -> None:
        """Записать информацию об алгоритме."""
        algo = result["algorithm"]

        ws.append(["Параметр алгоритма", "Значение"])
        ws.append(["Итераций выполнено", algo["total_iterations"]])
        ws.append(["Сходимость достигнута", "Да" if algo["convergence_achieved"] else "Нет"])
        ws.append([])

        ws.append(["Ранги критериев"])
        for category, rank in algo["ranks"].items():
            ws.append([category, rank])
        ws.append([])

        ws.append(["Коэффициенты приоритетности (K_i = 1/R_i)"])
        for category, coeff in algo["priority_coefficients"].items():
            ws.append([category, f"{coeff:.2f}"])
```

---

#### 1.2. Создать `backend/modules/export/pdf_exporter.py`

```python
from typing import Dict, Any
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.units import cm
from io import BytesIO
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Без GUI

class PDFExporter:
    """Экспорт результатов оптимизации в PDF."""

    def export(self, result: Dict[str, Any]) -> BytesIO:
        """
        Экспортировать результаты в PDF.

        Args:
            result: Результат оптимизации

        Returns:
            BytesIO с PDF файлом
        """
        output = BytesIO()
        doc = SimpleDocTemplate(output, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        # Заголовок
        title = Paragraph("Отчет по оптимизации площадей КРТ", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 0.5*cm))

        # 1. Входные параметры
        story.append(Paragraph("1. Входные параметры", styles['Heading1']))
        params_data = [
            ["Параметр", "Значение"],
            ["Площадь участка", f"{result.get('land_area_ga', 0)} га"],
            ["Плотность застройки", result.get('density', 0)],
            ["Количество жителей", result.get('population', 0)],
        ]
        params_table = Table(params_data)
        params_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(params_table)
        story.append(Spacer(1, 0.5*cm))

        # 2. Сравнение сценариев
        story.append(Paragraph("2. Сравнение сценариев", styles['Heading1']))
        comparison_data = self._build_comparison_table(result)
        comparison_table = Table(comparison_data)
        comparison_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(comparison_table)
        story.append(Spacer(1, 0.5*cm))

        # 3. График сходимости
        story.append(Paragraph("3. График сходимости", styles['Heading1']))
        chart_image = self._create_convergence_chart(result)
        story.append(chart_image)

        # 4. Алгоритм
        story.append(PageBreak())
        story.append(Paragraph("4. Информация об алгоритме", styles['Heading1']))
        algo_data = self._build_algorithm_table(result)
        algo_table = Table(algo_data)
        algo_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(algo_table)

        # Сборка PDF
        doc.build(story)
        output.seek(0)

        return output

    def _build_comparison_table(self, result: Dict[str, Any]) -> list:
        """Построить таблицу сравнения."""
        base = result["base_scenario"]
        optimized = result["optimized_scenario"]

        data = [
            ["Показатель", "Базовый", "Оптимизированный", "Улучшение"],
            [
                "F_соц",
                f"{base['f_social']:.3f}",
                f"{optimized['f_social']:.3f}",
                f"+{result['improvement']['percent']:.1f}%"
            ],
        ]

        for category in ["education", "medical", "sport"]:
            base_val = base["areas"][category]
            opt_val = optimized["areas"][category]
            change = ((opt_val - base_val) / base_val * 100) if base_val > 0 else 0

            data.append([
                category.capitalize(),
                f"{base_val:.0f} м²",
                f"{opt_val:.0f} м²",
                f"+{change:.1f}%"
            ])

        return data

    def _create_convergence_chart(self, result: Dict[str, Any]):
        """Создать график сходимости."""
        iterations = [step["iteration"] for step in result["iterations"]]
        f_social_values = [step["f_social"] for step in result["iterations"]]

        plt.figure(figsize=(8, 4))
        plt.plot(iterations, f_social_values, marker='o', linestyle='-', color='b')
        plt.xlabel("Итерация")
        plt.ylabel("F_соц")
        plt.title("График сходимости алгоритма")
        plt.grid(True)

        # Сохранить в BytesIO
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150)
        img_buffer.seek(0)
        plt.close()

        from reportlab.platypus import Image
        return Image(img_buffer, width=15*cm, height=7.5*cm)

    def _build_algorithm_table(self, result: Dict[str, Any]) -> list:
        """Построить таблицу информации об алгоритме."""
        algo = result["algorithm"]

        data = [
            ["Итераций выполнено", algo["total_iterations"]],
            ["Сходимость", "Да" if algo["convergence_achieved"] else "Нет"],
        ]

        return data
```

---

### 2. Создать API endpoints

#### 2.1. Обновить `backend/api/routes_optimizer.py`

```python
from fastapi.responses import StreamingResponse
from backend.modules.export import ExcelExporter, PDFExporter

@router.get("/optimizer/export/excel")
async def export_excel(
    land_area_ga: float,
    density: float,
    population: int,
) -> StreamingResponse:
    """
    Экспортировать результаты оптимизации в Excel.

    Returns:
        Excel файл (.xlsx)
    """
    # Выполнить оптимизацию
    optimizer = BalanceOptimizer(land_area_ga, density, population)
    result = optimizer.optimize()

    # Экспортировать
    exporter = ExcelExporter()
    excel_file = exporter.export(result.to_dict())

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=optimization_result.xlsx"
        }
    )

@router.get("/optimizer/export/pdf")
async def export_pdf(
    land_area_ga: float,
    density: float,
    population: int,
) -> StreamingResponse:
    """
    Экспортировать результаты оптимизации в PDF.

    Returns:
        PDF файл (.pdf)
    """
    # Выполнить оптимизацию
    optimizer = BalanceOptimizer(land_area_ga, density, population)
    result = optimizer.optimize()

    # Экспортировать
    exporter = PDFExporter()
    pdf_file = exporter.export(result.to_dict())

    return StreamingResponse(
        pdf_file,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=optimization_result.pdf"
        }
    )
```

---

### 3. Добавить кнопки экспорта в UI

#### 3.1. Обновить `OptimizerDemo.tsx`

```tsx
const handleExportExcel = () => {
  const params = new URLSearchParams({
    land_area_ga: params.land_area_ga.toString(),
    density: params.density.toString(),
    population: params.population.toString(),
  });

  window.open(`/api/optimizer/export/excel?${params}`, '_blank');
};

const handleExportPDF = () => {
  const params = new URLSearchParams({
    land_area_ga: params.land_area_ga.toString(),
    density: params.density.toString(),
    population: params.population.toString(),
  });

  window.open(`/api/optimizer/export/pdf?${params}`, '_blank');
};

// В JSX добавить кнопки:
<Button onClick={handleExportExcel}>Экспорт в Excel</Button>
<Button onClick={handleExportPDF}>Экспорт в PDF</Button>
```

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint4_export.md`

**В отчёте должны быть:**

1. ✅ `ExcelExporter` класс создан
2. ✅ `PDFExporter` класс создан
3. ✅ API endpoints `/export/excel` и `/export/pdf` созданы
4. ✅ Кнопки экспорта добавлены в UI
5. ✅ Excel файл содержит 4 листа (параметры, сравнение, итерации, алгоритм)
6. ✅ PDF файл содержит таблицы и график сходимости
7. ✅ Файлы скачиваются корректно
8. ✅ Пример Excel файла в отчете
9. ✅ Пример PDF файла в отчете
10. ✅ Нет linting-ошибок

---

## Constraints

- **Max files:** 4 файла (excel_exporter.py, pdf_exporter.py, routes_optimizer.py, OptimizerDemo.tsx)
- **Библиотеки:** openpyxl, reportlab, matplotlib
- **Type hints:** Обязательны
- **PEP 8:** Обязателен

---

## Acceptance Criteria

- [ ] `ExcelExporter` класс реализован
- [ ] `PDFExporter` класс реализован
- [ ] API endpoint `/export/excel` работает
- [ ] API endpoint `/export/pdf` работает
- [ ] Excel файл содержит все данные
- [ ] PDF файл содержит таблицы и график
- [ ] Кнопки экспорта в UI
- [ ] Файлы скачиваются при клике
- [ ] Стилизация таблиц в Excel
- [ ] График сходимости в PDF
- [ ] Нет linting-ошибок
- [ ] Примеры файлов в отчете
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-20 (3-4 часа работы)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 3.1 — BalanceOptimizer (DONE)

**Блокирует задачи:**
- Task 5.x — Финальная документация

---

**Приоритет:** 🟢 P2 (для демонстрации)

**Сложность:** Medium (3-4 часа)

**Важность:** Высокая для защиты диссертации (экспорт в диссертацию и презентацию)

