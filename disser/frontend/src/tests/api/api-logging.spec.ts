import { postFinanceCalc, getLogs } from '../../services/api';
import type { ProjectInput } from '../../services/contracts';

describe('API Logging Tests', () => {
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

  beforeEach(() => {
    sessionStorage.clear();
  });

  test('logs are written to sessionStorage', async () => {
    await postFinanceCalc(testProject);

    // Ждем немного для обработки логов
    await new Promise(resolve => setTimeout(resolve, 100));

    const logs = getLogs();

    expect(Array.isArray(logs)).toBe(true);
    expect(logs.length).toBeGreaterThanOrEqual(2); // req + res

    // Проверяем наличие запроса
    const reqLog = logs.find(log => log.dir === 'req');
    expect(reqLog).toBeDefined();
    expect(reqLog.method).toBe('POST');
    expect(reqLog.url).toContain('/finance/calc');

    // Проверяем наличие ответа
    const resLog = logs.find(log => log.dir === 'res');
    expect(resLog).toBeDefined();
    expect(resLog.status).toBe(200);
    expect(typeof resLog.durationMs).toBe('number');
    expect(resLog.durationMs).toBeGreaterThan(0);
  });

  test('logs are properly formatted JSON', async () => {
    await postFinanceCalc(testProject);

    await new Promise(resolve => setTimeout(resolve, 100));

    const rawLogs = sessionStorage.getItem('apiLogs');
    expect(rawLogs).toBeDefined();

    // Проверяем, что это валидный JSON
    expect(() => JSON.parse(rawLogs!)).not.toThrow();

    const parsedLogs = JSON.parse(rawLogs!);
    expect(Array.isArray(parsedLogs)).toBe(true);
    expect(parsedLogs.length).toBeGreaterThan(0);

    // Проверяем структуру каждого лога
    parsedLogs.forEach((log: any) => {
      expect(log).toHaveProperty('ts');
      expect(log).toHaveProperty('dir');
      expect(['req', 'res', 'err']).toContain(log.dir);
    });
  });
});
