from pydantic import BaseModel, Field, field_validator
from typing import Literal, List
from datetime import date

class Timeline(BaseModel):
    t0: date
    horizon_quarters: int = Field(..., ge=4, le=40)  # Quarterly horizon
    period_scale: Literal["quarter"] = "quarter"  # Fixed to quarter
    discount_rate_annual: float = Field(..., ge=0.0, le=1.0)

    # Project calendar in quarters
    construction_start_q: int = Field(..., ge=1)
    construction_end_q: int = Field(..., ge=1)
    sales_start_q: int = Field(..., ge=1)

    @field_validator("construction_end_q", "sales_start_q")
    @classmethod
    def validate_quarter_limits(cls, v, info):
        if hasattr(info, 'data') and 'horizon_quarters' in info.data:
            if v > info.data['horizon_quarters']:
                raise ValueError(f"Quarter {v} exceeds horizon {info.data['horizon_quarters']}")
        return v

    @field_validator("construction_end_q")
    @classmethod
    def validate_construction_sequence(cls, v, info):
        if hasattr(info, 'data') and 'construction_start_q' in info.data:
            start = info.data['construction_start_q']
            if start >= v:
                raise ValueError("Construction start must be before end")
        return v

class Sales(BaseModel):
    area_sqm: float = Field(..., ge=0.0)
    avg_price_per_sqm: float = Field(..., ge=0.0)
    vat_included: bool
    schedule: Literal["front_loaded", "linear", "back_loaded"]

class Capex(BaseModel):
    hard_cost_mln: float = Field(..., ge=0.0)
    soft_cost_mln: float = Field(..., ge=0.0)
    infra_cost_mln: float = Field(..., ge=0.0)
    land_cost_mln: float = Field(..., ge=0.0)
    indexation_annual: float = Field(..., ge=0.0)
    vat_rate: float = Field(..., ge=0.0, le=1.0)

class Taxes(BaseModel):
    income_tax_rate: float = Field(..., ge=0.0, le=1.0)
    property_tax_mln: float = Field(..., ge=0.0)
    other_taxes_mln: float = Field(..., ge=0.0)

class Revenue(BaseModel):
    """Quarterly revenue data from Excel"""
    revenue_q: List[float] = Field(..., min_length=1)  # Quarterly revenue amounts

class Costs(BaseModel):
    """Quarterly costs data from Excel"""
    capex_construction_q: List[float] = Field(..., min_length=1)
    capex_infra_q: List[float] = Field(..., min_length=1)
    capex_soft_q: List[float] = Field(..., min_length=1)
    opex_q: List[float] = Field(..., min_length=1)
    vat_in_q: List[float] = Field(..., min_length=1)
    vat_out_q: List[float] = Field(..., min_length=1)

class FinanceInput(BaseModel):
    timeline: Timeline
    sales: Sales
    capex: Capex
    taxes: Taxes
    revenue: Revenue = None  # Optional for backward compatibility
    costs: Costs = None      # Optional for backward compatibility

    @field_validator("timeline", "sales", "capex", "taxes")
    @classmethod
    def validate_positive_values(cls, v):
        for field_name, field_value in v.__dict__.items():
            if isinstance(field_value, (int, float)) and field_value < 0:
                raise ValueError(f"{field_name} must be non-negative")
        return v
