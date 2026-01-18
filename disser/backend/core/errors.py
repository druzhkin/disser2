"""Custom exceptions for backend."""


class ValidationError(Exception):
    """Validation error exception."""

    pass


class CalculationError(Exception):
    """Calculation error exception."""

    pass


class ConstraintViolationError(Exception):
    """Constraint violation error."""

    pass

