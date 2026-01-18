import { useProjectStore } from '../../app/store/projectStore';
import type { ProjectInput } from '../../services/contracts';

describe('Project Store Tests', () => {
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
    const store = useProjectStore.getState();
    store.reset();
    localStorage.clear();
    sessionStorage.clear();
  });

  test('calcFinance populates lastResult', async () => {
    const store = useProjectStore.getState();

    // Устанавливаем тестовый проект
    store.setFromLegacyForms(testProject);

    // Выполняем расчет
    await store.calcFinance();

    // Проверяем результаты
    expect(store.lastResult).toBeDefined();
    expect(store.lastResult!.kpi).toBeDefined();
    expect(typeof store.lastResult!.kpi.npv).toBe('number');
    expect(store.lastResult!.kpi.npv).toBeGreaterThan(0);
    expect(Array.isArray(store.lastResult!.cashflow)).toBe(true);
    expect(store.lastResult!.cashflow.length).toBeGreaterThan(0);
  });

  test('saveLocal and loadLocal work correctly', async () => {
    const store = useProjectStore.getState();

    // Устанавливаем данные и выполняем расчет
    store.setFromLegacyForms(testProject);
    await store.calcFinance();

    // Сохраняем
    store.saveLocal();

    // Очищаем store
    store.reset();
    expect(store.current).toBeNull();
    expect(store.lastResult).toBeNull();

    // Загружаем
    store.loadLocal();

    // Проверяем восстановление
    expect(store.current).toBeDefined();
    expect(store.current!.site.name).toBe(testProject.site.name);
    expect(store.lastResult).toBeDefined();
    expect(store.lastResult!.kpi.npv).toBeGreaterThan(0);
  });

  test('setFromLegacyForms merges data correctly', () => {
    const store = useProjectStore.getState();

    // Устанавливаем частичные данные
    store.setSite(testProject.site);
    store.setPrices(testProject.prices);
    store.setFinance(testProject.finance);

    // Проверяем, что данные установлены
    expect(store.current).toBeDefined();
    expect(store.current!.site.name).toBe(testProject.site.name);
    expect(store.current!.prices.resiPrice).toBe(testProject.prices.resiPrice);
    expect(store.current!.finance.discountRateAnnual).toBe(testProject.finance.discountRateAnnual);

    // Проверяем, что другие поля undefined
    expect(store.current!.structure).toBeUndefined();
  });
});
