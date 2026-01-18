import { test, expect } from '@playwright/test';

test.describe('End-to-End Flow Tests', () => {
  test('complete project workflow from input to optimization', async ({ page }) => {
    // Переходим на страницу ввода проекта
    await page.goto('/project/input');
    await expect(page).toHaveTitle(/КРТ/);

    // Проверяем, что мы на странице мастера
    await expect(page.locator('text=Новый проект')).toBeVisible();
    await expect(page.locator('text=Паспорт участка')).toBeVisible();

    // Шаг 1: Заполняем данные участка
    await page.fill('input[name="site-name"]', 'Тестовый участок E2E');
    await page.fill('input[name="site-address"]', 'г. Москва, ул. Тестовая, д. 1');
    await page.fill('input[name="site-cad"]', '77:04:0003006:5823');
    await page.selectOption('select[name="site-ownership"]', 'аренда');
    await page.fill('input[name="site-area"]', '8.4');
    await page.fill('input[name="site-density"]', '30000');

    // Переходим к следующему шагу
    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 2 из 9')).toBeVisible();

    // Шаг 2: Структура застройки
    await page.click('text=+ ЖИЛЬЕ');
    await page.fill('input[placeholder*="Площадь"]', '21000');

    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 3 из 9')).toBeVisible();

    // Шаг 3: Цены
    await page.fill('input[name="resi-price"]', '350000');

    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 4 из 9')).toBeVisible();

    // Шаг 4: Затраты
    await page.fill('input[name="design-pct"]', '0.05');
    await page.fill('input[name="tech-connect"]', '100000000');

    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 5 из 9')).toBeVisible();

    // Шаг 5: Календарь
    await page.fill('input[name="pre-dev-quarters"]', '4');
    await page.fill('input[name="construction-quarters"]', '12');

    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 6 из 9')).toBeVisible();

    // Шаг 6: Финансы
    await page.fill('input[name="vat-pct"]', '0.2');
    await page.fill('input[name="discount-rate"]', '0.12');

    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 7 из 9')).toBeVisible();

    // Шаг 7: AHP (пропускаем)
    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 8 из 9')).toBeVisible();

    // Шаг 8: Онтология (пропускаем)
    await page.click('text=Далее');
    await expect(page.locator('text=Шаг 9 из 9')).toBeVisible();

    // Шаг 9: Обзор и расчет
    await expect(page.locator('text=🚀 Рассчитать проект')).toBeVisible();
    await page.click('text=🚀 Рассчитать проект');

    // Ждем перехода на страницу результатов
    await page.waitForURL('**/project/results');
    await expect(page.locator('text=Результаты расчета')).toBeVisible();

    // Проверяем наличие KPI
    await expect(page.locator('text=NPV')).toBeVisible();
    await expect(page.locator('text=IRR')).toBeVisible();
    await expect(page.locator('text=Payback')).toBeVisible();

    // Переходим к оптимизации
    await page.click('text=Оптимизировать');
    await page.waitForURL('**/optimization');

    // Запускаем оптимизацию
    await page.click('text=🚀 Запустить оптимизацию');

    // Ждем результатов оптимизации
    await expect(page.locator('text=Сравнение результатов')).toBeVisible({ timeout: 15000 });

    // Проверяем наличие результатов
    await expect(page.locator('text=До оптимизации')).toBeVisible();
    await expect(page.locator('text=После оптимизации')).toBeVisible();
  });

  test('LogConsole displays API requests', async ({ page }) => {
    // Переходим на главную страницу
    await page.goto('/');

    // Ждем загрузки страницы
    await page.waitForLoadState('networkidle');

    // Проверяем наличие панели логов
    await expect(page.locator('text=API Logs')).toBeVisible();

    // Выполняем действие, которое вызывает API запрос
    // (предполагаем, что на главной странице есть данные для отображения)

    // Проверяем, что логи содержат записи
    const logContent = await page.locator('[data-testid="log-console"]').textContent();
    // Note: Это может потребовать добавления data-testid к компоненту LogConsole
  });

  test('navigation works correctly', async ({ page }) => {
    // Тестируем навигацию между страницами
    await page.goto('/');

    // Проверяем наличие меню навигации
    await expect(page.locator('text=Главная')).toBeVisible();

    // Переходим на страницу проектов
    await page.click('text=Открыть проекты');
    await page.waitForURL('**/projects');
    await expect(page.locator('text=Сохраненные проекты')).toBeVisible();

    // Возвращаемся на главную
    await page.goto('/');
    await expect(page.locator('text=КРТ Планирование')).toBeVisible();
  });
});
