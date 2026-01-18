import { postFinanceCalc, getLogs } from "@/services/api";
import type { ProjectInput } from "@/services/contracts";

test("API logging works", async () => {
  const fake: ProjectInput = {
    site: { name: "Тест", address: "", cadNumber: "77:77:0000000:0000", ownership: "аренда", areaGa: 1, densityM2PerHa: 10000 },
    structure: [], prices: { resiPrice: 100000, aptsPrice: 0, commPriceShell: 0 },
    costs: {}, calendar: { preDevQuarters: 1, designQuarters: 1, constructionQuarters: 1, landscapingQuarters: 1 },
    finance: { vatPct: 0.2, propertyTaxPct: 0.02, incomeTaxPct: 0.2, discountRateAnnual: 0.12 }
  };
  try {
    await postFinanceCalc(fake);
  } catch {}

  const logs = getLogs();
  expect(logs.length).toBeGreaterThan(0);
});
