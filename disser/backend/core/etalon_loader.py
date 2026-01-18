"""Загрузчик эталонных данных из JSON."""

import json
import os
from typing import Any, Dict, List

from backend.core.logger import get_logger

log = get_logger("etalon_loader")


def load_etalon_data() -> Dict[str, Any]:
    """
    Загрузить эталонные данные из JSON.

    Returns:
        Dict с эталонными данными финмодели

    Raises:
        FileNotFoundError: Если файл не найден
        json.JSONDecodeError: Если JSON невалиден
    """
    file_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "etalon_financial_model.json",
    )

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        log.info(
            "Loaded etalon data: %d quarters, %d parameters",
            len(data["quarters"]),
            len(data["parameters"]),
        )

        return data

    except FileNotFoundError:
        log.error("Etalon data file not found: %s", file_path)
        raise
    except json.JSONDecodeError as e:
        log.error("Invalid JSON in etalon data file: %s", e)
        raise


def get_quarterly_cashflow() -> List[float]:
    """
    Получить квартальный кеш-флоу из эталона.

    Returns:
        List[float]: Free Cash Flow по кварталам
    """
    data = load_etalon_data()
    return data["parameters"]["fcf"]["values"]


def calculate_etalon_npv(discount_rate: float = 0.12) -> float:
    """
    Рассчитать NPV по эталонным данным.

    Args:
        discount_rate: Ставка дисконтирования (годовая, от 0 до 1)

    Returns:
        float: NPV (руб)
    """
    fcf = get_quarterly_cashflow()
    # Квартальная ставка = (1 + годовая_ставка) ^ (1/4) - 1
    quarterly_rate = (1 + discount_rate) ** (1 / 4) - 1

    npv = 0.0
    for i, cf in enumerate(fcf):
        npv += cf / ((1 + quarterly_rate) ** i)

    log.info(
        "Etalon NPV: %.0f руб (discount rate %.1f%%)",
        npv,
        discount_rate * 100,
    )

    return npv


def get_etalon_summary() -> Dict[str, Any]:
    """
    Получить сводку эталонных данных.

    Returns:
        Dict с итоговыми показателями
    """
    data = load_etalon_data()
    return data["summary"]

