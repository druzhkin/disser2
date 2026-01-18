"""Экспорт результатов оптимизации в PDF."""

from typing import Dict, Any, List
from io import BytesIO
import matplotlib
matplotlib.use('Agg')  # Без GUI
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
)
from reportlab.lib.units import cm


class PDFExporter:
    """Экспорт результатов BalanceOptimizer в формат PDF."""

    def export(self, result: Dict[str, Any]) -> BytesIO:
        """
        Экспортировать результаты оптимизации в PDF.

        Args:
            result: Словарь результатов из BalanceOptimizerResult.to_dict()

        Returns:
            BytesIO объект с PDF файлом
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
        params_data = self._build_parameters_table(result)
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
        if chart_image:
            story.append(chart_image)
        story.append(Spacer(1, 0.5*cm))

        # 4. Алгоритм
        story.append(PageBreak())
        story.append(Paragraph("4. Информация об алгоритме", styles['Heading1']))
        algo_data = self._build_algorithm_table(result)
        algo_table = Table(algo_data)
        algo_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        story.append(algo_table)

        # Сборка PDF
        doc.build(story)
        output.seek(0)

        return output

    def _build_parameters_table(self, result: Dict[str, Any]) -> List[List[str]]:
        """Построить таблицу входных параметров."""
        input_data = result.get("input", {})

        return [
            ["Параметр", "Значение"],
            ["Площадь участка (га)", str(input_data.get("land_area_ga", ""))],
            ["Плотность застройки", str(input_data.get("density", ""))],
            ["Количество жителей", str(input_data.get("population", ""))],
            ["Доля нежилой", str(input_data.get("non_residential_ratio", ""))],
        ]

    def _build_comparison_table(self, result: Dict[str, Any]) -> List[List[str]]:
        """Построить таблицу сравнения сценариев."""
        base = result.get("base_scenario", {})
        optimized = result.get("optimized_scenario", {})
        improvement_pct = result.get("f_social_improvement_percent", 0)

        data = [
            ["Показатель", "Базовый", "Оптимизированный", "Улучшение"],
            [
                "F_социальный",
                f"{base.get('f_social', 0):.3f}",
                f"{optimized.get('f_social', 0):.3f}",
                f"+{improvement_pct:.1f}%"
            ],
        ]

        categories = {
            "education": "Образование (м²)",
            "medical": "Медицина (м²)",
            "sport": "Спорт (м²)",
        }

        for category, label in categories.items():
            base_val = base.get("areas", {}).get(category, 0)
            opt_val = optimized.get("areas", {}).get(category, 0)
            change = ((opt_val - base_val) / base_val * 100) if base_val > 0 else 0

            data.append([
                label,
                f"{base_val:.0f}",
                f"{opt_val:.0f}",
                f"+{change:.1f}%"
            ])

        return data

    def _create_convergence_chart(self, result: Dict[str, Any]) -> Image:
        """Создать график сходимости."""
        iterations_data = result.get("iterations", [])

        if not iterations_data:
            return None

        iterations = [step.get("iteration", 0) for step in iterations_data]
        f_social_values = [step.get("f_social", 0) for step in iterations_data]

        plt.figure(figsize=(10, 5))
        plt.plot(iterations, f_social_values, marker='o', linestyle='-', color='blue', linewidth=2)
        plt.xlabel("Итерация", fontsize=12)
        plt.ylabel("F_социальный", fontsize=12)
        plt.title("График сходимости алгоритма", fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        # Сохранить в BytesIO
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()

        return Image(img_buffer, width=15*cm, height=7.5*cm)

    def _build_algorithm_table(self, result: Dict[str, Any]) -> List[List[str]]:
        """Построить таблицу информации об алгоритме."""
        data = [
            ["Параметр алгоритма", "Значение"],
            ["Итераций выполнено", str(result.get("total_iterations", 0))],
            ["Сходимость достигнута", "Да" if result.get("convergence_achieved") else "Нет"],
        ]

        # Ранги
        data.append(["", ""])
        data.append(["Ранги критериев", ""])
        for category, rank in result.get("ranks", {}).items():
            data.append([f"  {category}", str(rank)])

        # Коэффициенты приоритетности
        data.append(["", ""])
        data.append(["Коэффициенты приоритетности (K_i = 1/R_i)", ""])
        for category, coeff in result.get("priority_coefficients", {}).items():
            data.append([f"  {category}", f"{coeff:.3f}"])

        return data

