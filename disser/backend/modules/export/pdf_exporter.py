"""Экспорт результатов оптимизации в PDF."""

from typing import Dict, Any, List
from io import BytesIO
import matplotlib
matplotlib.use('Agg')  # Без GUI
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
)
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import os


class PDFExporter:
    """Экспорт результатов BalanceOptimizer в формат PDF."""

    def __init__(self):
        """Инициализация с регистрацией шрифтов для кириллицы."""
        self._register_fonts()

    def _register_fonts(self):
        """Зарегистрировать шрифты с поддержкой кириллицы."""
        try:
            # Попытка найти шрифты с кириллицей в стандартных путях
            font_paths = [
                ('C:\\Windows\\Fonts\\arial.ttf', 'CustomArial'),  # Windows Arial
                ('C:\\Windows\\Fonts\\calibri.ttf', 'CustomCalibri'),  # Windows Calibri
                ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'DejaVuSans'),  # Linux
                ('/System/Library/Fonts/Supplemental/Arial.ttf', 'ArialUnicode'),  # macOS
            ]

            self.font_name = 'Helvetica'  # Default fallback

            for font_path, font_name in font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    self.font_name = font_name
                    break

        except Exception as e:
            # Fallback на стандартный шрифт
            self.font_name = 'Helvetica'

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

        # Создать стили с поддержкой кириллицы
        styles = getSampleStyleSheet()

        # Применить зарегистрированный шрифт
        styles['Title'].fontName = self.font_name
        styles['Heading1'].fontName = self.font_name
        styles['Normal'].fontName = self.font_name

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
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),  # Все ячейки
            ('FONTNAME', (0, 0), (-1, 0), self.font_name),  # Заголовок bold (если есть)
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
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),  # Все ячейки
            ('FONTNAME', (0, 0), (-1, 0), self.font_name),  # Заголовок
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
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),  # Все ячейки
            ('FONTNAME', (0, 0), (-1, 0), self.font_name),  # Заголовок
        ]))
        story.append(algo_table)

        # Сборка PDF
        doc.build(story)
        output.seek(0)

        return output

    def _build_parameters_table(self, result: Dict[str, Any]) -> List[List[str]]:
        """Построить таблицу входных параметров из base_scenario."""
        base = result.get("base_scenario", {})
        tep = base.get("tep_result", {})

        return [
            ["Параметр", "Значение"],
            ["Площадь участка (га)", str(tep.get("land_area_ga", "N/A"))],
            ["Плотность застройки", str(tep.get("density", "N/A"))],
            ["Количество жителей", str(tep.get("population", "N/A"))],
            ["Доля нежилой", str(tep.get("non_residential_ratio", "N/A"))],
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
            "education_area": "Образование (м²)",
            "medical_area": "Медицина (м²)",
            "sport_area": "Спорт (м²)",
            "retail_area": "Ретейл (м²)",
            "jobs_area": "Рабочие места (м²)",
        }

        for field_name, label in categories.items():
            base_val = base.get(field_name, 0)
            opt_val = optimized.get(field_name, 0)
            change = ((opt_val - base_val) / base_val * 100) if base_val > 0 else 0

            data.append([
                label,
                f"{base_val:.0f}",
                f"{opt_val:.0f}",
                f"+{change:.1f}%" if change >= 0 else f"{change:.1f}%"
            ])

        return data

    def _create_convergence_chart(self, result: Dict[str, Any]) -> Image:
        """Создать график сходимости."""
        iterations_data = result.get("iterations", [])

        if not iterations_data:
            return None

        iterations = [step.get("iteration", 0) for step in iterations_data]
        f_social_values = [step.get("f_social", 0) for step in iterations_data]

        # Настройка matplotlib для кириллицы
        plt.rcParams['font.family'] = 'DejaVu Sans'
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Liberation Sans']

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

