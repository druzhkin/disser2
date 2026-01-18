import { postFinanceCalc, postFinanceOptimize } from '../../services/api';
import type { ProjectInput } from '../../services/contracts';

describe('API Integration Tests', () => {
  const testProject: ProjectInput = {
    site: {
      name: 'Тестовый участок',
      address: 'г. Москва, ул. Тестовая, д. 1',
      cadNumber: '77:04:0003006:5823',
      ownership: 'аренда',
      areaGa: 8.4,
      densityM2PerHa: 30000,
      lat: 55.7558,
      lng: 37.6176
    },
    structure: [
      {
        code: 'ЖИЛЬЕ',
        areaM2: 21000,
        notes: 'Многоквартирные дома'
      },
      {
        code: 'КОММЕРЦИЯ',
        areaM2: 4200,
        notes: 'Торговые помещения'
      }
    ],
    prices: {
      resiPrice: 350000,
      aptsPrice: 0,
      commPriceShell: 400000,
      commPriceFinish: 0,
      parkingPricePerUnit: 0,
      discountResi: 0,
      discountApts: 0,
      discountComm: 0
    },
    costs: {
      designPctOfCapex: 0.05,
      techConnectRub: 100000000,
      smpHousingRubM2: 160000,
      smpCommRubM2: 140000,
      opexAnnualRub: 50000000
    },
    calendar: {
      preDevQuarters: 4,
      designQuarters: 4,
      constructionQuarters: 12,
      landscapingQuarters: 4,
      salesStartPhase: 'после_РС',
      salesPaceDuringConstructionPct: 25,
      salesPaceAfterCommissionPct: 75
    },
    finance: {
      vatPct: 0.2,
      propertyTaxPct: 0.02,
      incomeTaxPct: 0.2,
      discountRateAnnual: 0.12
    }
  };

  test('postFinanceCalc returns valid result', async () => {
    const response = await postFinanceCalc(testProject);

    expect(response).toBeDefined();
    expect(response.kpi).toBeDefined();
    expect(typeof response.kpi.npv).toBe('number');
    expect(typeof response.kpi.irrAnnual).toBe('number');
    expect(response.kpi.irrAnnual).toBeGreaterThan(0);
    expect(Array.isArray(response.cashflow)).toBe(true);
    expect(response.cashflow.length).toBeGreaterThan(0);
  });

  test('postFinanceOptimize improves KPIs', async () => {
    const optimizeRequest = {
      project: testProject,
      targets: { irrMinAnnual: 0.15, npvMin: 100000000 },
      weights: { financial: 0.7, social: 0.3 }
    };

    const response = await postFinanceOptimize(optimizeRequest);

    expect(response).toBeDefined();
    expect(response.kpiBefore).toBeDefined();
    expect(response.kpiAfter).toBeDefined();
    expect(Array.isArray(response.structureBefore)).toBe(true);
    expect(Array.isArray(response.structureAfter)).toBe(true);
    expect(Array.isArray(response.trajectory)).toBe(true);

    // IRR после оптимизации должен быть не хуже
    expect(response.kpiAfter.irrAnnual).toBeGreaterThanOrEqual(response.kpiBefore.irrAnnual);
  });
});
