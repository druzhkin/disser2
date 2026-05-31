"""Экспорт результатов оптимизации в Excel."""

from typing import Dict, Any
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill


class ExcelExporter:
    """Экспорт результатов BalanceOptimizer в формат Excel (.xlsx)."""

    def export(self, result: Dict[str, Any]) -> BytesIO:
        """
        Экспортировать результаты оптимизации в Excel.

        Args:
            result: Словарь результатов из BalanceOptimizerResult.to_dict()

        Returns:
            BytesIO объект с Excel файлом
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
        """Записать входные параметры из base_scenario."""
        base = result.get("base_scenario", {})
        tep = base.get("tep_result", {})

        ws.append(["Входные параметры", ""])
        ws.append(["Параметр", "Значение"])
        ws.append(["Площадь участка (га)", tep.get("land_area_ga", "N/A")])
        ws.append(["Плотность застройки", tep.get("density", "N/A")])
        ws.append(["Количество жителей", tep.get("population", "N/A")])
        ws.append(["Доля нежилой", tep.get("non_residential_ratio", "N/A")])

        # Стилизация заголовков
        ws["A1"].font = Font(bold=True, size=14)
        ws["A2"].font = Font(bold=True)
        ws["B2"].font = Font(bold=True)

        # Автоширина
        ws.column_dimensions["A"].width = 30
        ws.column_dimensions["B"].width = 20

    def _write_comparison(self, ws, result: Dict[str, Any]) -> None:
        """Записать сравнение базового и оптимизированного сценариев."""
        base = result.get("base_scenario", {})
        optimized = result.get("optimized_scenario", {})

        # Заголовок
        ws.append(["Сравнение сценариев", "", "", ""])
        ws.append(["Показатель", "Базовый", "Оптимизированный", "Изменение"])

        # F_соц
        ws.append([
            "F_социальный",
            f"{base.get('f_social', 0):.3f}",
            f"{optimized.get('f_social', 0):.3f}",
            f"+{result.get('f_social_improvement_percent', 0):.1f}%"
        ])

        # Площади
        categories = {
            "education_area": "Образование (м²)",
            "medical_area": "Медицина (м²)",
            "sport_area": "Спорт (м²)",
            "retail_area": "Ретейл (м²)",
            "jobs_area": "Рабочие места (м²)"
        }

        for field_name, label in categories.items():
            base_val = base.get(field_name, 0)
            opt_val = optimized.get(field_name, 0)
            change = ((opt_val - base_val) / base_val * 100) if base_val > 0 else 0

            ws.append([
                label,
                f"{base_val:.0f}",
                f"{opt_val:.0f}",
                f"+{change:.1f}%" if change >= 0 else f"{change:.1f}%"
            ])

        # Стилизация
        ws["A1"].font = Font(bold=True, size=14)
        header_row = ws["2:2"]
        for cell in header_row:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        # Автоширина
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["C"].width = 18
        ws.column_dimensions["D"].width = 15

    def _write_iterations(self, ws, result: Dict[str, Any]) -> None:
        """Записать историю итераций."""
        iterations = result.get("iterations", [])

        ws.append(["История итераций", "", ""])
        ws.append(["Итерация", "F_соц", "Площадь (м²)"])

        for step in iterations:
            ws.append([
                step.get("iteration", 0),
                f"{step.get('f_social', 0):.4f}",
                f"{step.get('total_area_used', 0):.0f}"
            ])

        # Стилизация
        ws["A1"].font = Font(bold=True, size=14)
        header_row = ws["2:2"]
        for cell in header_row:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")

        # Автоширина
        ws.column_dimensions["A"].width = 15
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["C"].width = 18

    def _write_algorithm(self, ws, result: Dict[str, Any]) -> None:
        """Записать информацию об алгоритме."""
        ws.append(["Информация об алгоритме", ""])
        ws.append(["Параметр", "Значение"])
        ws.append(["Итераций выполнено", result.get("total_iterations", 0)])
        ws.append(["Сходимость достигнута", "Да" if result.get("convergence_achieved") else "Нет"])

        # Ранги
        ws.append([])
        ws.append(["Ранги критериев", ""])
        for category, rank in result.get("ranks", {}).items():
            ws.append([f"  {category}", rank])

        # Коэффициенты
        ws.append([])
        ws.append(["Коэффициенты приоритетности (K_i = 1/R_i)", ""])
        for category, coeff in result.get("priority_coefficients", {}).items():
            ws.append([f"  {category}", f"{coeff:.3f}"])

        # Стилизация
        ws["A1"].font = Font(bold=True, size=14)
        ws["A2"].font = Font(bold=True)
        ws["B2"].font = Font(bold=True)

        # Автоширина
        ws.column_dimensions["A"].width = 35
        ws.column_dimensions["B"].width = 15

