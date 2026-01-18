from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

from loguru import logger

LOGS_DIR = Path(__file__).parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

logger.remove()

logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
)

logger.add(
    LOGS_DIR / "backend_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="7 days",
    encoding="utf-8",
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
)


def get_logger(name: str):
    return logger.bind(name=name)


def log_request(
    log,
    method: str,
    url: str,
    status: int,
    duration_ms: float,
    size_bytes: int = 0,
):
    log.info(f"{method} {url} -> {status} ({duration_ms:.1f}ms, {size_bytes} bytes)")


def log_calculation(log, operation: str, params: Dict[str, Any], result: Dict[str, Any]):
    if operation == "finance_calc":
        kpi = result.get("kpi", {})
        log.info(
            "Finance calc: NPV={npv:.0f}, IRR={irr:.3f}, Payback={payback}",
            npv=kpi.get("npv", 0),
            irr=kpi.get("irrAnnual", 0),
            payback=kpi.get("payback_quarter", 0),
        )
    elif operation == "optimization":
        log.info("Optimization completed: %s iterations", len(result.get("trajectory", [])))
    elif operation == "ahp":
        log.info("AHP analysis: siteIndex={:.3f}", result.get("siteIndex", 0))
    elif operation == "ontology":
        log.info("Ontology analysis: deficitIndex={:.3f}", result.get("deficitIndex", 0))
    elif operation == "tep":
        log.info("TEP calculation: %s objects", len(result.get("requiredObjects", [])))
