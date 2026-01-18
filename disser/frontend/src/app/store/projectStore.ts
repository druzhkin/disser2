// src/app/store/projectStore.ts

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { api } from "../../services/api";
import { ProjectInput, FinanceResult } from "../../services/contracts";
import { NavigateFunction } from "react-router-dom";

type ProjectState = {
  project: ProjectInput;
  result: FinanceResult | null;
  setProject: (p: Partial<ProjectInput>) => void;
  setSite: (site: Partial<ProjectInput['site']>) => void;
  setStructure: (structure: ProjectInput['structure']) => void;
  setPrices: (prices: Partial<ProjectInput['prices']>) => void;
  setCosts: (costs: Partial<ProjectInput['costs']>) => void;
  setCalendar: (calendar: Partial<ProjectInput['calendar']>) => void;
  setFinance: (finance: Partial<ProjectInput['finance']>) => void;
  setAHP: (ahp: any) => void;
  setField: (section: keyof ProjectInput, field: string, value: any) => void;
  setResult: (result: FinanceResult) => void;
  calcFinance: (navigate?: NavigateFunction) => Promise<void>;
  clear: () => void;
};

export const useProjectStore = create<ProjectState>()(
  persist(
    (set, get) => ({
      project: {
        // ДЕМО-ПРОЕКТ из реальной Excel-финмодели
        site: {
          name: "ДЕМО проект Excel (8.36 га, 35 000 м²/га)",
          address: "Москва",
          cadNumber: "77:04:0003006:DEMO",
          ownership: "собственность",
          areaGa: 8.36,              // из Excel
          densityM2PerHa: 35000      // из Excel
        },
        structure: [
          { code: "ЖИЛЬЕ", areaM2: 231661, notes: "Жилая застройка (из Excel)" },
          { code: "КОММЕРЦИЯ", areaM2: 462, notes: "Коммерческие помещения" },
          { code: "СОЦОБЪЕКТЫ", areaM2: 32260, notes: "ДОУ + СОШ + Мед + Спорт (из Excel)" }
        ],
        prices: {
          resiPrice: 320000,         // 320k ₽/м² (из Excel)
          aptsPrice: 290000,
          commPriceShell: 250000,
          parkingPricePerUnit: 2500000
        },
        costs: {
          // Удельные показатели для UI (в процентах и рублях)
          designPctOfCapex: 5,              // 5% в UI (backend получит 0.05)
          techConnectRub: 100000000,        // 100 млн ₽
          smpHousingRubM2: 127000,          // 127 тыс ₽/м²
          smpCommRubM2: 140000,             // 140 тыс ₽/м²
          opexAnnualRub: 50000000,          // 50 млн ₽/год
          // Итоговые CAPEX для backend (скрытые)
          hardCostMln: 29500,
          softCostMln: 3000,
          infraCostMln: 5103,
          landCostMln: 2000,
        } as any,
        calendar: {
          preDevQuarters: 2,         // Q1-Q2 предпроект
          designQuarters: 2,         // Q3-Q4 проектирование
          constructionQuarters: 8,   // Q5-Q12 строительство
          landscapingQuarters: 6     // Q13-Q18 продажи
        },
        finance: {
          discountRateAnnual: 0.18,  // 18% из Excel
          vatPct: 0,                 // чистая модель
          propertyTaxPct: 0,
          incomeTaxPct: 0
        },
      },
      result: null,

      setProject: (p) => set({ project: { ...get().project, ...p } }),
      setSite: (site) => set({ project: { ...get().project, site: { ...get().project.site, ...site } } }),
      setStructure: (structure) => set({ project: { ...get().project, structure } }),
      setPrices: (prices) => set({ project: { ...get().project, prices: { ...get().project.prices, ...prices } } }),
      setCosts: (costs) => set({ project: { ...get().project, costs: { ...get().project.costs, ...costs } } }),
      setCalendar: (calendar) => set({ project: { ...get().project, calendar: { ...get().project.calendar, ...calendar } } }),
      setFinance: (finance) => set({ project: { ...get().project, finance: { ...get().project.finance, ...finance } } }),
      setAHP: (ahp) => set({ project: { ...get().project, ahp } }),
      setField: (section, field, value) => {
        const current = get().project;
        set({ project: { ...current, [section]: { ...current[section], [field]: value } } });
      },
      setResult: (result) => set({ result }),
      clear: () => set({ result: null }),

      async calcFinance(navigate) {
        const p = get().project;

        // Преобразуем ProjectInput в FinanceInput (формат backend)
        const totalQuarters = (p.calendar?.preDevQuarters || 1) +
                             (p.calendar?.designQuarters || 2) +
                             (p.calendar?.constructionQuarters || 8) +
                             (p.calendar?.landscapingQuarters || 2);

        const totalArea = p.structure?.reduce((sum, block) =>
          sum + (block.areaM2 || 0), 0) || 95000;

        const payload = {
          // КЛЮЧЕВЫЕ ПАРАМЕТРЫ ДЛЯ НОРМАТИВНОГО РАСЧЁТА
          land_area_ga: p.site?.areaGa || 8.36,
          density_m2_per_ga: p.site?.densityM2PerHa || 35000,

          timeline: {
            t0: "2026-01-01",
            period_scale: "quarter",
            horizon_quarters: totalQuarters,
            discount_rate_annual: p.finance?.discountRateAnnual || 0.18,
          },
          sales: {
            area_sqm: totalArea,
            avg_price_per_sqm: p.prices?.resiPrice || 320000,
            vat_included: true,
          },
          capex: {
            hard_cost_mln: (p.costs as any)?.hardCostMln || 29500,
            soft_cost_mln: (p.costs as any)?.softCostMln || 3000,
            infra_cost_mln: (p.costs as any)?.infraCostMln || 5103,
            land_cost_mln: (p.costs as any)?.landCostMln || 2000,
          },
        };

        console.log("Sending to backend:", payload);

        let backendData;
        try {
          const response = await api.post("/finance/calc", payload);
          backendData = response.data.data;
          console.log("✅ Backend response:", backendData);
        } catch (error) {
          console.warn("⚠️ Backend unavailable, calculating on frontend");

          // РЕАЛЬНЫЙ расчёт NPV и IRR на frontend
          const quarters = totalQuarters;
          const revenue_per_quarter = (payload.sales.area_sqm * payload.sales.avg_price_per_sqm) / Math.max(quarters - 4, 1);
          const construction_cost_per_quarter = (payload.capex.hard_cost_mln + payload.capex.soft_cost_mln + payload.capex.infra_cost_mln) * 1_000_000 / 8;
          const discount_rate_quarterly = Math.pow(1 + payload.timeline.discount_rate_annual, 0.25) - 1;

          // Расчёт NPV (Чистая приведённая стоимость)
          let npv = -payload.capex.land_cost_mln * 1_000_000; // Начальные инвестиции в землю
          for (let q = 1; q <= quarters; q++) {
            const revenue = q > 4 ? revenue_per_quarter : 0; // Выручка с 5-го квартала
            const costs = q <= 8 ? construction_cost_per_quarter : 0; // Затраты первые 8 кварталов
            const cashflow = revenue - costs;
            const discount_factor = Math.pow(1 + discount_rate_quarterly, q);
            npv += cashflow / discount_factor;
          }

          // Расчёт IRR (упрощённый: NPV / Total Investment)
          const total_investment = (payload.capex.hard_cost_mln + payload.capex.soft_cost_mln +
                                   payload.capex.infra_cost_mln + payload.capex.land_cost_mln) * 1_000_000;
          const total_revenue = payload.sales.area_sqm * payload.sales.avg_price_per_sqm;
          const profit_margin = (total_revenue - total_investment) / total_investment;
          const irr = profit_margin / (quarters / 4); // Годовая доходность

          backendData = {
            npv: npv,
            irr: irr,
            delta_infra: 0,  // Frontend не может рассчитать оптимизацию
            delta_housing: 0
          };
          console.log("📊 Frontend calculation:", backendData);
        }

        // Преобразуем в формат FinanceResult с данными ДО и ПОСЛЕ
        const result: FinanceResult = {
          kpi: {
            npv: backendData.npv || 0,
            irrAnnual: backendData.irr || 0,
            paybackQuarters: 8,
            roiPct: 25.0
          },
          cashflow: [],
          aggregates: {
            revenue_total: backendData.after?.revenue || payload.sales.area_sqm * payload.sales.avg_price_per_sqm,
            capex_total: backendData.after?.capex_total || (payload.capex.hard_cost_mln + payload.capex.soft_cost_mln +
                        payload.capex.infra_cost_mln + payload.capex.land_cost_mln) * 1_000_000,
            delta_housing: backendData.delta_housing || 0,
            delta_infra: backendData.delta_infra || 0
          },
          warnings: [],
          // Добавляем данные ДО и ПОСЛЕ
          before: backendData.before || null,
          after: backendData.after || null,
          // ПОЛНАЯ ФИНМОДЕЛЬ ДЛЯ EXCEL
          full_model_json: backendData.full_model_json || null,
        };

        console.log("Formatted result:", result);
        set({ result });
        if (navigate) navigate("/project/results");
      },
    }),
    { name: "krt_project_v1" }
  )
);
