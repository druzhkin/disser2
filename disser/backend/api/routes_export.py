"""API routes для экспорта результатов оптимизации."""

from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.core.logger import get_logger
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer

router = APIRouter(tags=["export"])
log = get_logger("routes_export")


@router.get("/export/excel")
def export_excel(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
) -> StreamingResponse:
    """
    Экспортировать результаты оптимизации в Excel.

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки [1.0, 5.0]
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]

    Returns:
        Excel файл (.xlsx)
    """
    try:
        log.info("Excel export: area=%.1f ga, density=%.1f", land_area_ga, density)

        # Выполнить оптимизацию
        optimizer = BalanceOptimizer(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            non_residential_ratio=non_residential_ratio,
        )
        result = optimizer.optimize()

        # Ленивый импорт (чтобы не падать если нет openpyxl)
        from backend.modules.export import ExcelExporter

        # Экспортировать в Excel
        exporter = ExcelExporter()
        excel_file = exporter.export(result.to_dict())

        log.info("Excel export completed")

        return StreamingResponse(
            excel_file,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": "attachment; filename=optimization_result.xlsx"
            }
        )
    except Exception as exc:
        log.error("Excel export error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/export/pdf")
def export_pdf(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
) -> StreamingResponse:
    """
    Экспортировать результаты оптимизации в PDF.

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки [1.0, 5.0]
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]

    Returns:
        PDF файл (.pdf)
    """
    try:
        log.info("PDF export: area=%.1f ga, density=%.1f", land_area_ga, density)

        # Выполнить оптимизацию
        optimizer = BalanceOptimizer(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            non_residential_ratio=non_residential_ratio,
        )
        result = optimizer.optimize()

        # Ленивый импорт (чтобы не падать если нет matplotlib/reportlab)
        try:
            from backend.modules.export import PDFExporter
        except ImportError as e:
            raise HTTPException(
                status_code=503,
                detail=f"PDF export unavailable: {str(e)}. Install: pip install matplotlib reportlab"
            )

        # Экспортировать в PDF
        exporter = PDFExporter()
        pdf_file = exporter.export(result.to_dict())

        log.info("PDF export completed")

        return StreamingResponse(
            pdf_file,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=optimization_result.pdf"
            }
        )
    except Exception as exc:
        log.error("PDF export error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))

