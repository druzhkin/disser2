import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import OptimizationPage from '../../pages/Optimization/OptimizationPage';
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

describe('Optimization Page UI Tests', () => {
  beforeEach(async () => {
    const store = useProjectStore.getState();
    store.reset();

    // Устанавливаем тестовый проект и выполняем расчет
    store.setFromLegacyForms(testProject);
    await store.calcFinance();
  });

  test('displays optimization parameters', () => {
    renderWithRouter(<OptimizationPage />);

    expect(screen.getByText('Параметры оптимизации')).toBeInTheDocument();
    expect(screen.getByText('Целевые показатели')).toBeInTheDocument();
    expect(screen.getByText('Весовые коэффициенты')).toBeInTheDocument();
  });

  test('shows optimization button', () => {
    renderWithRouter(<OptimizationPage />);

    const optimizeButton = screen.getByText('🚀 Запустить оптимизацию');
    expect(optimizeButton).toBeInTheDocument();
    expect(optimizeButton).toBeEnabled();
  });

  test('allows changing optimization parameters', () => {
    renderWithRouter(<OptimizationPage />);

    // Находим поля ввода IRR
    const irrInput = screen.getByDisplayValue('15.00');
    expect(irrInput).toBeInTheDocument();

    // Меняем значение
    fireEvent.change(irrInput, { target: { value: '16' } });
    expect(irrInput).toHaveValue('16.00');
  });

  test('weight sliders work correctly', () => {
    renderWithRouter(<OptimizationPage />);

    // Проверяем начальные значения весов
    expect(screen.getByText('Финансовая эффективность: 70%')).toBeInTheDocument();
    expect(screen.getByText('Социальная эффективность: 30%')).toBeInTheDocument();
    expect(screen.getByText('Сумма весов: 100%')).toBeInTheDocument();
  });

  test('shows results after optimization', async () => {
    renderWithRouter(<OptimizationPage />);

    const optimizeButton = screen.getByText('🚀 Запустить оптимизацию');
    fireEvent.click(optimizeButton);

    // Ждем появления результатов
    await waitFor(() => {
      expect(screen.getByText('Сравнение результатов')).toBeInTheDocument();
    }, { timeout: 10000 });

    // Проверяем наличие блоков сравнения
    expect(screen.getByText('До оптимизации')).toBeInTheDocument();
    expect(screen.getByText('После оптимизации')).toBeInTheDocument();
  });

  test('displays trajectory chart', async () => {
    renderWithRouter(<OptimizationPage />);

    const optimizeButton = screen.getByText('🚀 Запустить оптимизацию');
    fireEvent.click(optimizeButton);

    await waitFor(() => {
      expect(screen.getByText('Траектория оптимизации')).toBeInTheDocument();
    }, { timeout: 10000 });

    expect(screen.getByText('График траектории оптимизации')).toBeInTheDocument();
  });

  test('shows structure changes', async () => {
    renderWithRouter(<OptimizationPage />);

    const optimizeButton = screen.getByText('🚀 Запустить оптимизацию');
    fireEvent.click(optimizeButton);

    await waitFor(() => {
      expect(screen.getByText('Изменения в структуре застройки')).toBeInTheDocument();
    }, { timeout: 10000 });
  });
});
