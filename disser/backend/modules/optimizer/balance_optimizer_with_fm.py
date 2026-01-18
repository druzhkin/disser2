# -*- coding: utf-8 -*-
"""
BalanceOptimizer with Reconstructed Financial Model Integration
Интегрирует воссозданную финмодель в оптимизацию площадей.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
import logging

from backend.modules.optimizer.balance_optimizer import (
    BalanceOptimizer as BaseBalanceOptimizer,
    Scenario, IterationStep, BalanceOptimizerResult
)
from backend.models.reconstructed_financial_model import ReconstructedFinancialModel

log = logging.getLogger("balance_optimizer_fm")


class BalanceOptimizerWithFM(BaseBalanceOptimizer):
    """
    BalanceOptimizer с интеграцией воссозданной финансовой модели.

    Добавляет возможность:
    - Расчет NPV и IRR для каждого сценария на основе FM
    - Пересчет FM при изменении площадей
    - Оптимизация с учетом финансовых показателей
    """

    def __init__(
        self,
        land_area_ga: float,
        density: float,
        population: int,
        convergence_threshold: float = 0.001,
        max_iterations: int = 100,
        delta_s: float = 100.0,
        land_use_coeff: float = 0.7,
        non_residential_ratio: float = 0.15,
        use_financial_model: bool = True,
    ) -> None:
        """
        Инициализация с опциональной FM.

        Args:
            use_financial_model: Использовать воссозданную FM для расчетов KPI
        """
        # Инициализировать базовый оптимизатор
        super().__init__(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            convergence_threshold=convergence_threshold,
            max_iterations=max_iterations,
            delta_s=delta_s,
            land_use_coeff=land_use_coeff,
            non_residential_ratio=non_residential_ratio,
        )

        self.use_financial_model = use_financial_model
        self.fm_model: Optional[ReconstructedFinancialModel] = None

        # Инициализировать FM если требуется
        if use_financial_model:
            self._initialize_fm()

    def _initialize_fm(self) -> None:
        """Инициализировать воссозданную финмодель."""
        try:
            backend_dir = Path(__file__).parent.parent.parent
            excel_path = str(backend_dir / "data" / "Финмодель JOIS.xlsx")
            structure_path = str(backend_dir / "data" / "excel_structure.json")
            blocks_path = str(backend_dir / "data" / "blocks.json")

            self.fm_model = ReconstructedFinancialModel(
                excel_path=excel_path,
                structure_path=structure_path,
                blocks_path=blocks_path,
            )
            log.info("Reconstructed Financial Model initialized")

        except Exception as e:
            log.warning(f"Failed to initialize FM: {e}")
            self.fm_model = None
            self.use_financial_model = False

    def calculate_financial_kpi(self, scenario: Scenario) -> Dict[str, float]:
        """
        Рассчитать финансовые KPI для сценария с использованием FM.

        Args:
            scenario: Сценарий с площадями объектов

        Returns:
            Словарь с KPI (npv, irr, llcr, net_profit)
        """
        if not self.use_financial_model or self.fm_model is None:
            # Вернуть заглушку если FM не доступна
            return {
                "npv": 0.0,
                "irr": 0.0,
                "llcr": 0.0,
                "net_profit": 0.0,
                "revenue": 0.0,
                "capex": 0.0,
            }

        try:
            # Пересчитать FM с новыми площадями
            # Сопоставление: площади объектов → параметры FM
            input_params = self._map_scenario_to_fm_inputs(scenario)

            # Пересчитать модель
            results = self.fm_model.recalculate(input_params)

            # Извлечь KPI
            kpi_result = {
                "npv": results.get("kpi", {}).get("npv", 0.0),
                "irr": results.get("kpi", {}).get("irr", 0.0),
                "llcr": results.get("kpi", {}).get("llcr", 0.0),
                "net_profit": results.get("kpi", {}).get("net_profit", 0.0),
                "revenue": results.get("revenue", {}).get("total", 0.0),
                "capex": results.get("capex", {}).get("total", 0.0),
            }

            log.info(
                f"FM KPI calculated: NPV={kpi_result['npv']:.0f}, "
                f"IRR={kpi_result['irr']*100:.2f}%, "
                f"Net Profit={kpi_result['net_profit']:.0f}"
            )

            return kpi_result

        except Exception as e:
            log.warning(f"FM calculation failed: {e}")
            return {
                "npv": 0.0,
                "irr": 0.0,
                "llcr": 0.0,
                "net_profit": 0.0,
                "revenue": 0.0,
                "capex": 0.0,
            }

    def _map_scenario_to_fm_inputs(self, scenario: Scenario) -> Dict[str, float]:
        """
        Сопоставить площади сценария параметрам FM.

        Args:
            scenario: Сценарий с площадями

        Returns:
            Словарь {cell_ref: value} для пересчета FM
        """
        # Примерное сопоставление (зависит от реальной структуры FM)
        # Нужно уточнить реальные ячейки в Excel

        total_infrastructure = (
            scenario.education_area +
            scenario.medical_area +
            scenario.sport_area +
            scenario.retail_area +
            scenario.jobs_area
        )

        return {
            # Примеры (нужно уточнить реальные координаты из FM)
            "G19": scenario.total_area_used,  # Жилая площадь
            "G20": total_infrastructure,      # Коммерческая площадь
            "G21": total_infrastructure,      # Инфраструктура
        }

    def optimize(self) -> BalanceOptimizerResult:
        """
        Запустить оптимизацию с учетом финансовой модели.

        Returns:
            Результат оптимизации
        """
        # Запустить базовую оптимизацию
        result = super().optimize()

        # Если FM доступна, добавить финансовые метрики
        if self.use_financial_model and self.fm_model is not None:
            # Рассчитать финансовые KPI для обоих сценариев
            base_kpi = self.calculate_financial_kpi(result.base_scenario)
            optimized_kpi = self.calculate_financial_kpi(result.optimized_scenario)

            # Добавить финансовые данные в результат
            if not hasattr(result, 'financial_kpi'):
                result.financial_kpi = {}

            result.financial_kpi = {
                "base": base_kpi,
                "optimized": optimized_kpi,
                "improvement_npv": optimized_kpi["npv"] - base_kpi["npv"],
                "improvement_irr": optimized_kpi["irr"] - base_kpi["irr"],
            }

            log.info(
                f"Optimization complete with FM: "
                f"NPV improvement = {result.financial_kpi['improvement_npv']:.0f}"
            )

        return result

