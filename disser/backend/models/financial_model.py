"""Pydantic models for financial model."""

from typing import List

from pydantic import BaseModel, Field


class Timeline(BaseModel):
    """Project timeline."""

    periods: int = Field(..., description="Number of periods")
    start_date: str = Field(..., description="Start date")
    end_date: str = Field(..., description="End date")


class TEP(BaseModel):
    """Technical-Economic Parameters."""

    site_area_ga: float = Field(..., description="Site area in hectares")
    residential_area: float = Field(..., description="Residential area in m²")
    commercial_area: float = Field(..., description="Commercial area in m²")
    gfa: float = Field(..., description="Gross floor area in m²")


class Revenue(BaseModel):
    """Revenue data."""

    by_period: List[float] = Field(..., description="Revenue by period")
    total: float = Field(..., description="Total revenue")


class CAPEX(BaseModel):
    """Capital expenditure data."""

    by_period: List[float] = Field(..., description="CAPEX by period")
    total: float = Field(..., description="Total CAPEX")


class Financing(BaseModel):
    """Financing data."""

    loan_drawdown: List[float] = Field(..., description="Loan drawdown by period")
    interest: List[float] = Field(..., description="Interest paid by period")
    repayment: List[float] = Field(..., description="Loan repayment by period")
    balance: List[float] = Field(..., description="Loan balance by period")


class Taxes(BaseModel):
    """Tax data."""

    vat: List[float] = Field(..., description="VAT by period")
    profit_tax: List[float] = Field(..., description="Profit tax by period")
    property_tax: List[float] = Field(..., description="Property tax by period")


class CashFlow(BaseModel):
    """Cash flow data."""

    operating: List[float] = Field(..., description="Operating cash flow by period")
    investing: List[float] = Field(..., description="Investing cash flow by period")
    free: List[float] = Field(..., description="Free cash flow by period")


class KPI(BaseModel):
    """Key Performance Indicators."""

    total_cost: float = Field(..., description="Total cost (руб)")
    net_profit: float = Field(..., description="Net profit (руб)")
    irr: float = Field(..., description="Internal Rate of Return (0-1)")
    npv: float = Field(..., description="Net Present Value (руб)")
    cash_out: float = Field(..., description="Cash outflow (руб)")
    llcr: float = Field(..., description="Loan Life Cover Ratio")


class FinancialModel(BaseModel):
    """Complete financial model."""

    timeline: Timeline
    tep: TEP
    revenue: Revenue
    capex: CAPEX
    financing: Financing
    taxes: Taxes
    cashflow: CashFlow
    kpi: KPI

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "timeline": {
                    "periods": 97,
                    "start_date": "Q1 2024",
                    "end_date": "Q1 2028",
                },
                "tep": {
                    "site_area_ga": 2.28,
                    "residential_area": 130690,
                    "commercial_area": 1199,
                    "gfa": 150000,
                },
                "revenue": {"by_period": [], "total": 38000000000},
                "capex": {"by_period": [], "total": -29024000000},
                "financing": {
                    "loan_drawdown": [],
                    "interest": [],
                    "repayment": [],
                    "balance": [],
                },
                "taxes": {
                    "vat": [],
                    "profit_tax": [],
                    "property_tax": [],
                },
                "cashflow": {
                    "operating": [],
                    "investing": [],
                    "free": [],
                },
                "kpi": {
                    "total_cost": -29024000000,
                    "net_profit": 5871157253,
                    "irr": 0.0257,
                    "npv": 2745916544,
                    "cash_out": 6015944247,
                    "llcr": 1.20,
                },
            }
        }

