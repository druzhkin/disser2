from pydantic import BaseModel, Field, model_validator, field_validator
from typing import List, Literal, Optional, Union
from app.core.errors import ValidationError, ProfileError


class Site(BaseModel):
    name: str
    address: str
    cad_number: str
    ownership: Literal["собственность", "аренда"]
    area_ga: float = Field(..., gt=0)
    density_m2_per_ga: float = Field(..., gt=0)
    max_floors: Optional[int] = None


class Mix(BaseModel):
    residential_share: float = Field(..., ge=0.0, le=1.0)
    commercial_share: float = Field(..., ge=0.0, le=1.0)
    social_share: float = Field(..., ge=0.0, le=1.0)
    sellable_ratio_res: float = Field(..., ge=0.0, le=1.0)
    sellable_ratio_com: float = Field(..., ge=0.0, le=1.0)
    parking_count: int = Field(..., ge=0)
    parking_price: float = Field(..., ge=0.0)

    @model_validator(mode='after')
    def validate_mix_shares(self):
        total = self.residential_share + self.commercial_share + self.social_share
        if not (0.99 <= total <= 1.01):
            raise ValidationError("Сумма долей residential_share + commercial_share + social_share должна быть ≈ 1.0 (допуск 1%)", "mix")
        return self


class OtherItem(BaseModel):
    name: str
    qty: float = Field(..., ge=0.0)
    unit_price: float = Field(..., ge=0.0)


class Price(BaseModel):
    residential_per_m2: float = Field(..., ge=0.0)
    commercial_per_m2: float = Field(..., ge=0.0)
    other_items: List[OtherItem] = []


class Cost(BaseModel):
    residential_per_m2: float = Field(..., ge=0.0)
    commercial_per_m2: float = Field(..., ge=0.0)
    infra_lump_sum: float = Field(..., ge=0.0)
    land_lump_sum: float = Field(..., ge=0.0)
    soft_cost_pct_of_hard: float = Field(..., ge=0.0)
    opex_pct_of_revenue: float = Field(..., ge=0.0)
    opex_fixed_per_period: float = Field(..., ge=0.0)


class Calendar(BaseModel):
    periodicity: Literal["month", "quarter", "year"]
    horizon_periods: int = Field(..., ge=3)
    sales_profile: Union[Literal["linear", "s_curve", "frontloaded", "backloaded"], List[float]]
    capex_profile: Union[Literal["linear", "s_curve", "frontloaded", "backloaded"], List[float]]
    collections_lag_periods: int = Field(..., ge=0)
    costs_start_period: int = Field(..., ge=1)
    sales_start_period: int = Field(..., ge=1)

    @field_validator("sales_profile", "capex_profile")
    @classmethod
    def validate_profile(cls, v, info):
        if isinstance(v, list):
            if len(v) == 0:
                raise ProfileError("Профиль не может быть пустым списком", info.field_name)
            if any(x < 0 for x in v):
                raise ProfileError("Все значения профиля должны быть >= 0", info.field_name)
        return v


class Finance(BaseModel):
    discount_rate: float = Field(..., ge=0.0)
    include_tax: bool = False
    tax_profit_pct: float = Field(..., ge=0.0)
    min_irr_target: Optional[float] = Field(None, ge=0.0)


class CalcRequest(BaseModel):
    site: Site
    mix: Mix
    price: Price
    cost: Cost
    calendar: Calendar
    finance: Finance

    @model_validator(mode='after')
    def validate_calendar_periods(self):
        # Проверяем, что стартовые периоды не превышают horizon_periods
        if self.calendar.sales_start_period > self.calendar.horizon_periods:
            raise ValidationError("sales_start_period не может превышать horizon_periods", "calendar.sales_start_period")
        if self.calendar.costs_start_period > self.calendar.horizon_periods:
            raise ValidationError("costs_start_period не может превышать horizon_periods", "calendar.costs_start_period")
        return self

