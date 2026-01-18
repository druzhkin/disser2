import { postFinanceCalc } from '../../services/api';
import type { ProjectInput } from '../../services/contracts';

describe('Performance Tests', () => {
  const testProject: ProjectInput = {
    site: {
      name: 'Тестовый участок',
      address: 'г. Москва, ул. Тестовая, д. 1',
      cadNumber: '77:04:0003006:5823',
      ownership: 'аренда',
      areaGa: 8.4,
      densityM2PerHa: 30000
    },
    structure: [{
      code: 'ЖИЛЬЕ',
      areaM2: 21000
    }],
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

  test('API responds within 2 seconds average', async () => {
    const ITERATIONS = 10;
    const responseTimes: number[] = [];

    for (let i = 0; i < ITERATIONS; i++) {
      const startTime = Date.now();
      const response = await postFinanceCalc(testProject);
      const endTime = Date.now();

      const duration = endTime - startTime;
      responseTimes.push(duration);

      // Проверяем, что каждый ответ валиден
      expect(response).toBeDefined();
      expect(response.kpi).toBeDefined();
      expect(typeof response.kpi.npv).toBe('number');
      expect(response.kpi.npv).toBeGreaterThan(0);
    }

    const averageTime = responseTimes.reduce((sum, time) => sum + time, 0) / ITERATIONS;
    console.log(`Average response time: ${averageTime.toFixed(2)}ms`);

    // Проверяем среднее время
    expect(averageTime).toBeLessThan(2000); // 2 секунды
  });

  test('IRR values are stable across multiple calls', async () => {
    const ITERATIONS = 10;
    const irrValues: number[] = [];

    for (let i = 0; i < ITERATIONS; i++) {
      const response = await postFinanceCalc(testProject);
      irrValues.push(response.kpi.irrAnnual);
    }

    const maxIrr = Math.max(...irrValues);
    const minIrr = Math.min(...irrValues);
    const variation = maxIrr - minIrr;

    console.log(`IRR range: ${minIrr.toFixed(4)} - ${maxIrr.toFixed(4)} (variation: ${(variation * 100).toFixed(2)} pp)`);

    // IRR не должен колебаться более чем на 0.5 процентных пункта
    expect(variation).toBeLessThan(0.005);
  });

  test('all responses are successful', async () => {
    const ITERATIONS = 5;
    const promises = [];

    for (let i = 0; i < ITERATIONS; i++) {
      promises.push(postFinanceCalc(testProject));
    }

    const results = await Promise.all(promises);

    // Все ответы должны быть успешными
    results.forEach((result, index) => {
      expect(result).toBeDefined();
      expect(result.kpi).toBeDefined();
      expect(result.cashflow).toBeDefined();
      expect(result.cashflow.length).toBeGreaterThan(0);
    });
  });
});
