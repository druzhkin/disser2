import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ProjectWizardPage from '../../pages/ProjectWizard/ProjectWizardPage';
import { useProjectStore } from '../../app/store/projectStore';

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('Project Wizard UI Tests', () => {
  beforeEach(() => {
    const store = useProjectStore.getState();
    store.reset();
  });

  test('wizard renders with first step', () => {
    renderWithRouter(<ProjectWizardPage />);

    expect(screen.getByText('Новый проект')).toBeInTheDocument();
    expect(screen.getByText('Паспорт участка')).toBeInTheDocument();
    expect(screen.getByText('Шаг 1 из 9')).toBeInTheDocument();
  });

  test('navigation between steps works', async () => {
    renderWithRouter(<ProjectWizardPage />);

    // Начинаем с первого шага
    expect(screen.getByText('Паспорт участка')).toBeInTheDocument();

    // Нажимаем "Далее"
    const nextButton = screen.getByText('Далее');
    fireEvent.click(nextButton);

    // Должны перейти на следующий шаг
    await waitFor(() => {
      expect(screen.getByText('Шаг 2 из 9')).toBeInTheDocument();
    });
  });

  test('data persists between steps', async () => {
    renderWithRouter(<ProjectWizardPage />);

    // Устанавливаем данные через store (имитация заполнения формы)
    const store = useProjectStore.getState();
    store.setSite({
      name: 'Тестовый участок',
      address: 'г. Москва, ул. Тестовая, д. 1',
      cadNumber: '77:04:0003006:5823',
      ownership: 'аренда',
      areaGa: 8.4,
      densityM2PerHa: 30000
    });

    // Переходим на следующий шаг
    const nextButton = screen.getByText('Далее');
    fireEvent.click(nextButton);

    await waitFor(() => {
      expect(screen.getByText('Шаг 2 из 9')).toBeInTheDocument();
    });

    // Возвращаемся назад
    const prevButton = screen.getByText('Назад');
    fireEvent.click(prevButton);

    // Проверяем, что данные сохранились
    await waitFor(() => {
      expect(store.current?.site.name).toBe('Тестовый участок');
    });
  });

  test('step navigation via progress bar works', async () => {
    renderWithRouter(<ProjectWizardPage />);

    // Кликаем на шаг 3 в прогресс-баре
    const step3 = screen.getByText('3');
    fireEvent.click(step3);

    await waitFor(() => {
      expect(screen.getByText('Шаг 3 из 9')).toBeInTheDocument();
    });
  });
});
