"""Финансовая модель КРТ."""

from .engine import run_full_model, load_input_data, export_model
from .metrics import calc_npv, calc_irr, calc_roi, calc_payback
from .validator import validate_against_excel, load_excel_reference
from .xlsx_to_finmodel import parse_finmodel, export_financial_model

__all__ = [
    'run_full_model',
    'load_input_data',
    'export_model',
    'calc_npv', 
    'calc_irr', 
    'calc_roi', 
    'calc_payback',
    'validate_against_excel',
    'load_excel_reference',
    'parse_finmodel',
    'export_financial_model'
]
