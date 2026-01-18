// src/services/contracts.ts

export type UUID = string;

/** Паспорт участка */
export interface SitePassport {
  name: string;
  address: string;
  cadNumber: string;           // "77:04:0003006:5823"
  ownership: "собственность" | "аренда";
  areaGa: number;              // площадь участка, га
  densityM2PerHa: number;      // плотность, м²/га
  maxFloors?: number;
  lat?: number;
  lng?: number;
}

/** Структура застройки по блокам */
export interface StructureBlock {
  code: "ЖИЛЬЕ" | "КОММЕРЦИЯ" | "СОЦОБЪЕКТЫ" | "АППАРТАМЕНТЫ" | "МАШИНОМЕСТА";
  areaM2?: number;             // для ЖИЛЬЕ/КОММЕРЦИЯ/СОЦОБЪЕКТЫ/АППАРТАМЕНТЫ
  qtyUnits?: number;           // для МАШИНОМЕСТА
  notes?: string;
}

/** Цены и дисконты */
export interface PricesConfig {
  resiPrice: number;           // руб/м²
  aptsPrice: number;           // руб/м²
  commPriceShell: number;      // руб/м²
  commPriceFinish?: number;    // руб/м²
  parkingPricePerUnit?: number;
  discountResi?: number;       // %
  discountApts?: number;       // %
  discountComm?: number;       // %
}

/** CAPEX/OPEX, подключение, удельные сметы */
export interface CostsConfig {
  designPctOfCapex?: number;   // %
  techConnectRub?: number;     // руб (подключения)
  smpHousingRubM2?: number;    // смета жил., руб/м²
  smpCommRubM2?: number;       // смета комм., руб/м²
  opexAnnualRub?: number;      // ежегодные OPEX, руб/год
}

/** Календарный план */
export interface CalendarConfig {
  preDevQuarters: number;
  designQuarters: number;
  constructionQuarters: number;
  landscapingQuarters: number;
  salesStartPhase?: "до_РС" | "после_РС";
  salesPaceDuringConstructionPct?: number; // %/кв
  salesPaceAfterCommissionPct?: number;    // %/кв
}

/** Финансовые настройки */
export interface FinanceConfig {
  vatPct: number;              // НДС, %
  propertyTaxPct: number;      // налог на имущество, %
  incomeTaxPct: number;        // налог на прибыль, %
  discountRateAnnual: number;  // ставка дисконтирования (WACC), годовая, доля (0.12)
}

/** Веса МАИ (если заданы вручную) */
export interface AHPWeights {
  accessibility: number;
  ecology: number;
  transport: number;
  socialInfra: number;
  economics: number;
}

/** Вход проекта на расчёт */
export interface ProjectInput {
  site: SitePassport;
  structure: StructureBlock[];
  prices: PricesConfig;
  costs: CostsConfig;
  calendar: CalendarConfig;
  finance: FinanceConfig;
  ahp?: AHPWeights; // опционально
}

/** KPI финмодели */
export interface FinanceKPI {
  npv: number;                 // руб
  irrAnnual: number;           // доля (0.12 = 12%)
  paybackQuarters: number;     // кол-во кварталов
  roiPct: number;              // %
}

/** Ряд кэшфло */
export interface CashflowRow {
  period: number;              // 1..N (квартал)
  revenue: number;             // руб
  capex: number;               // руб (обычно < 0)
  opex: number;                // руб
  tax: number;                 // руб
  fcf: number;                 // руб
}

/** Ответ финмодели */
export interface FinanceResult {
  kpi: FinanceKPI;
  cashflow: CashflowRow[];
  warnings?: string[];         // опциональные предупреждения бэкенда
  aggregates?: {               // опциональные агрегаты (для квартальной модели)
    revenue_total: number;
    capex_total: number;
    delta_housing: number;
    delta_infra: number;
  };
  validation?: any;             // опциональная сверка с Excel
  // Данные ДО и ПОСЛЕ оптимизации
  before?: {
    tep: any;                  // ТЭП ДО оптимизации
    revenue: number;
    capex_total: number;
    capex_infra: number;
    npv: number;
    irr: number;
  };
  after?: {
    tep: any;                  // ТЭП ПОСЛЕ оптимизации
    revenue: number;
    capex_total: number;
    capex_infra: number;
    npv: number;
    irr: number;
  };
  // ПОЛНАЯ ФИНМОДЕЛЬ ДЛЯ ЭКСПОРТА В EXCEL
  full_model_json?: any;      // Детальные таблицы денежных потоков
}


/** Запрос оптимизации */
export interface OptimizeRequest {
  project: ProjectInput;
  targets: { irrMinAnnual: number; npvMin: number };
  weights: { financial: number; social: number };
}

/** Ответ оптимизации */
export interface OptimizeResult {
  kpiBefore: FinanceKPI;
  kpiAfter: FinanceKPI;
  structureBefore: StructureBlock[];
  structureAfter: StructureBlock[];
  trajectory: Array<{ iter: number; irrAnnual: number; npv: number; fSoc: number }>;
}

/** Результат AHP-анализа */
export interface AHPResult {
  siteIndex: number;           // 0..1
  criteriaScores: Record<string, number>;
}

/** Онтология (граф) */
export interface OntologyNode { id: string; label: string; group: string }
export interface OntologyEdge { from: string; to: string; weight: number }
export interface OntologyGraph { nodes: OntologyNode[]; edges: OntologyEdge[] }
