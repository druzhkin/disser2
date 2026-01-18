import * as XLSX from 'xlsx';
import { postFinanceCalc } from '../../services/api';
import type { ProjectInput } from '../../services/contracts';

const EXCEL_FILE_PATH = '../../../Финмодель JOIS.xlsx'; // Путь относительно frontend/src

describe('Finance Model Validation Tests', () => {
  let excelData: any = null;

  beforeAll(() => {
    try {
      // Попытка загрузить Excel файл
      const workbook = XLSX.readFile(EXCEL_FILE_PATH);
      const sheetName = workbook.SheetNames[0];
      const worksheet = workbook.Sheets[sheetName];
      excelData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
    } catch (error) {
      console.warn('Excel file not found:', EXCEL_FILE_PATH);
    }
  });

  test('Excel file exists and is readable', () => {
    if (!excelData) {
      throw new Error('Файл финмодели не найден. Поместите "Финмодель JOIS.xlsx" в корень проекта.');
    }
    expect(Array.isArray(excelData)).toBe(true);
    expect(excelData.length).toBeGreaterThan(0);
  });

  test.skip('NPV matches Excel within 1%', () => {
    if (!excelData) return;

    // TODO: Извлечь параметры из Excel и сравнить с API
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

    // TODO: Извлечь NPV из Excel данных
    // const excelNpv = extractNpvFromExcel(excelData);

    // TODO: Сравнить с API результатом
    // expect(Math.abs(apiResult.kpi.npv - excelNpv) / excelNpv).toBeLessThan(0.01);
  });

  test.skip('IRR matches Excel within 0.1 pp', () => {
    if (!excelData) return;

    // Аналогично NPV тесту
    // TODO: Сравнить IRR
  });

  test.skip('FCF matches Excel trend', () => {
    if (!excelData) return;

    // TODO: Сравнить тренд FCF
  });
});
