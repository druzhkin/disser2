import { test, expect } from "@playwright/test";

test("Finance API responds correctly", async ({ request }) => {
  const response = await request.post("http://127.0.0.1:5175/api/finance/calc", {
    data: {
      timeline: {
        t0: "2026-01-01",
        period_scale: "quarter",
        horizon_quarters: 8,
        discount_rate_annual: 0.18,
        construction_start_q: 1,
        construction_end_q: 8,
        sales_start_q: 5
      },
      sales: {
        area_sqm: 95000,
        avg_price_per_sqm: 320000,
        vat_included: true,
        schedule: "front_loaded"
      },
      capex: {
        hard_cost_mln: 14500,
        soft_cost_mln: 1800,
        infra_cost_mln: 2200,
        land_cost_mln: 1200,
        indexation_annual: 0.08,
        vat_rate: 0.20
      },
      taxes: {
        income_tax_rate: 0.20,
        property_tax_mln: 0,
        other_taxes_mln: 0
      }
    },
  });
  expect(response.status()).toBe(200);
  const data = await response.json();
  expect(data.status).toBe("ok");
  expect(data.data.irr).toBeGreaterThan(0);
  expect(data.data.npv).toBeGreaterThan(0);
});
