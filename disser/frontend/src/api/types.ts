// Зеркало типов backend (app/finance/schema.py)

export interface Site {
  name: string;
  address: string;
  cad_number: string;
  ownership: 'собственность' | 'аренда';
  area_ga: number;
  density_m2_per_ga: number;
  lat?: number;
  lon?: number;
  max_floors?: number;
}

export interface Mix {
  residential_share: number;
  commercial_share: number;
  social_share: number;
  sellable_ratio_res: number;
  sellable_ratio_com: number;
  parking_count: number;
  parking_price: number;
}

export interface OtherItem {
  name: string;
  qty: number;
  unit_price: number;
}

export interface Price {
  residential_per_m2: number;
  commercial_per_m2: number;
  other_items: OtherItem[];
}

export interface Cost {
  residential_per_m2: number;
  commercial_per_m2: number;
  infra_lump_sum: number;
  land_lump_sum: number;
  soft_cost_pct_of_hard: number;
  opex_pct_of_revenue: number;
  opex_fixed_per_period: number;
}

export interface Calendar {
  periodicity: 'month' | 'quarter' | 'year';
  horizon_periods: number;
  sales_profile: 'linear' | 's_curve' | 'frontloaded' | 'backloaded' | number[];
  capex_profile: 'linear' | 's_curve' | 'frontloaded' | 'backloaded' | number[];
  collections_lag_periods: number;
  costs_start_period: number;
  sales_start_period: number;
}

export interface Finance {
  discount_rate: number;
  include_tax: boolean;
  tax_profit_pct: number;
  min_irr_target?: number;
}

// Запрос на расчет
export interface ProjectRequest {
  site: Site;
  mix: Mix;
  price: Price;
  cost: Cost;
  calendar: Calendar;
  finance: Finance;
}

// Площади в ответе
export interface Areas {
  gfa_total: number;
  res_total: number;
  com_total: number;
  soc_total: number;
  res_sell: number;
  com_sell: number;
}

// KPI в ответе
export interface KPI {
  npv: number;
  irr: number;
  payback_period: number;
  roi: number;
  revenue_total: number;
  capex_total: number;
  opex_total: number;
}

// Полный ответ API
export interface ApiResponse {
  periodicity: 'month' | 'quarter' | 'year';
  horizon_periods: number;
  areas: Areas;
  streams: {
    revenue: number[];
    capex: number[];
    opex: number[];
    tax: number[];
    fcf: number[];
  };
  kpi: KPI;
  site_index?: number;
  deficits?: Record<string, number>;
  recommendations?: string[];
  warnings?: string[];
  infrastructure_warnings?: string[];
  site_warnings?: string[];
}

// Ошибки API
export interface ApiError {
  code: string;
  message: string;
  field?: string;
}

// Сохраненный проект
export interface SavedProject {
  id: string;
  name: string;
  date: string;
  irr: number;
  npv: number;
  data: ProjectRequest;
}
