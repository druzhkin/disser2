import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ResultsPage from '../../pages/Results/ResultsPage';
import { useProjectStore } from '../../app/store/projectStore';
import type { ProjectInput } from '../../services/contracts';

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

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

describe('Results Page UI Tests', () => {
  beforeEach(async () => {
    const store = useProjectStore.getState();
    store.reset();

    // Устанавливаем тестовый проект и выполняем расчет
    store.setFromLegacyForms(testProject);
    await store.calcFinance();
  });

  test('displays KPI cards when results are available', async () => {
    renderWithRouter(<ResultsPage />);

    await waitFor(() => {
      expect(screen.getByText('Результаты расчета')).toBeInTheDocument();
    });

    // Проверяем наличие KPI карточек
    expect(screen.getByText(/NPV/)).toBeInTheDocument();
    expect(screen.getByText(/IRR/)).toBeInTheDocument();
    expect(screen.getByText(/Payback/)).toBeInTheDocument();
    expect(screen.getByText(/ROI/)).toBeInTheDocument();
  });

  test('displays cashflow table', async () => {
    renderWithRouter(<ResultsPage />);

    await waitFor(() => {
      expect(screen.getByText('Денежные потоки')).toBeInTheDocument();
    });

    // Проверяем наличие таблицы
    expect(screen.getByText('Период')).toBeInTheDocument();
    expect(screen.getByText('Выручка')).toBeInTheDocument();
    expect(screen.getByText('CAPEX')).toBeInTheDocument();
    expect(screen.getByText('FCF')).toBeInTheDocument();
  });

  test('displays FCF chart', async () => {
    renderWithRouter(<ResultsPage />);

    await waitFor(() => {
      expect(screen.getByText('График свободного денежного потока')).toBeInTheDocument();
    });
  });

  test('shows optimize button', async () => {
    renderWithRouter(<ResultsPage />);

    await waitFor(() => {
      const optimizeButton = screen.getByText('Оптимизировать');
      expect(optimizeButton).toBeInTheDocument();
      expect(optimizeButton).toBeEnabled();
    });
  });

  test('shows export buttons', async () => {
    renderWithRouter(<ResultsPage />);

    await waitFor(() => {
      expect(screen.getByText('Экспорт')).toBeInTheDocument();
    });

    // Проверяем наличие селекта формата
    const formatSelect = screen.getByDisplayValue('JSON');
    expect(formatSelect).toBeInTheDocument();
  });
});
