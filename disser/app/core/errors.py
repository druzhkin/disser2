"""Базовые исключения для системы планирования."""

from typing import Optional


class PlanningError(Exception):
    """Базовое исключение для ошибок планирования."""

    def __init__(self, message: str, code: str = "PLANNING_ERROR", field: Optional[str] = None):
        self.message = message
        self.code = code
        self.field = field
        super().__init__(self.message)


class ValidationError(PlanningError):
    """Ошибка валидации входных данных."""

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message, "VALIDATION_ERROR", field)


class ProfileError(PlanningError):
    """Ошибка в профилях распределения."""

    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message, "PROFILE_ERROR", field)


class CalculationError(PlanningError):
    """Ошибка в расчётах."""

    def __init__(self, message: str):
        super().__init__(message, "CALCULATION_ERROR")
