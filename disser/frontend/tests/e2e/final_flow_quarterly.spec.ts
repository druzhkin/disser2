/**
 * End-to-End тест: полный путь пользователя для квартальной финансовой модели.
 * Проверяет, что весь процесс работает на реальных данных.
 */

import { test, expect } from '@playwright/test';

test.describe('Квартальная финансовая модель - полный путь', () => {
  test('Полный квартальный финансовый flow', async ({ page }) => {
    // Переходим на страницу результатов (предполагаем, что данные уже введены)
    await page.goto('http://localhost:5173/results');

    // Ожидаем загрузки страницы результатов
    await page.waitForSelector('text=Результаты расчета', { timeout: 10000 });

    // Проверяем наличие переключателя периодов
    await expect(page.locator('select')).toBeVisible();

    // Проверяем, что по умолчанию выбран месячный режим
    const periodSelect = page.locator('select');
    await expect(periodSelect).toHaveValue('month');

    // Переключаемся на квартальный режим
    await periodSelect.selectOption('quarter');

    // Ожидаем загрузки квартальных результатов
    await page.waitForSelector('text=IRR', { timeout: 5000 });

    // Проверяем наличие квартальных KPI карточек
    await expect(page.locator('text=IRR (год.)')).toBeVisible();
    await expect(page.locator('text=NPV')).toBeVisible();
    await expect(page.locator('text=Payback')).toBeVisible();
    await expect(page.locator('text=ΔInfra')).toBeVisible();
    await expect(page.locator('text=ΔHousing')).toBeVisible();
    await expect(page.locator('text=Выручка')).toBeVisible();

    // Получаем и проверяем значения KPI
    const irrText = await page.locator('.bg-white.rounded-lg.shadow.p-4').filter({ hasText: 'IRR' }).textContent();
    const irrValue = parseFloat(irrText?.match(/(\d+\.?\d*)%/)?.[1] || '0');
    expect(irrValue).toBeGreaterThanOrEqual(12);

    // Проверяем ΔInfra (должно быть >= 0)
    const infraElement = page.locator('.bg-orange-50.rounded-lg').filter({ hasText: 'Изменение инфраструктуры' });
    const infraText = await infraElement.textContent();
    const infraMatch = infraText?.match(/([+-]?\d+\.?\d*)%/);
    if (infraMatch) {
      const infraValue = parseFloat(infraMatch[1]);
      expect(infraValue).toBeGreaterThanOrEqual(0);
    }

    // Проверяем ΔHousing (должно быть <= 0)
    const housingElement = page.locator('.bg-red-50.rounded-lg').filter({ hasText: 'Изменение жилой площади' });
    const housingText = await housingElement.textContent();
    const housingMatch = housingText?.match(/([+-]?\d+\.?\d*)%/);
    if (housingMatch) {
      const housingValue = parseFloat(housingMatch[1]);
      expect(housingValue).toBeLessThanOrEqual(0);
    }

    // Проверяем наличие графика FCF
    await expect(page.locator('text=FCF по периодам')).toBeVisible();

    // Проверяем наличие блока изменений площадей
    await expect(page.locator('text=Изменения площадей')).toBeVisible();
    await expect(page.locator('text=Ограничения: ΔHousing ≤ 0, ΔInfra ≥ 0')).toBeVisible();
  });

  test('Обработка ошибок в квартальном режиме', async ({ page }) => {
    // Переходим на страницу результатов
    await page.goto('http://localhost:5173/results');

    // Переключаемся на квартальный режим
    const periodSelect = page.locator('select');
    await periodSelect.selectOption('quarter');

    // Проверяем, что нет сообщения об ошибке (или есть graceful fallback)
    const errorMessages = page.locator('text=Error').or(page.locator('text=Ошибка'));
    await expect(errorMessages).not.toBeVisible({ timeout: 2000 });
  });

  test('Переключение между периодами', async ({ page }) => {
    await page.goto('http://localhost:5173/results');

    // Проверяем месячный режим
    await expect(page.locator('text=NPV')).toBeVisible();

    // Переключаемся на квартальный
    await page.locator('select').selectOption('quarter');
    await page.waitForSelector('text=IRR (год.)', { timeout: 5000 });

    // Проверяем квартальные метрики
    await expect(page.locator('text=ΔInfra')).toBeVisible();
    await expect(page.locator('text=ΔHousing')).toBeVisible();

    // Переключаемся обратно
    await page.locator('select').selectOption('month');
    await page.waitForSelector('text=NPV', { timeout: 5000 });

    // Проверяем, что вернулись к месячному режиму
    await expect(page.locator('text=ΔInfra')).not.toBeVisible();
  });

  test('Проверка предупреждений модели', async ({ page }) => {
    await page.goto('http://localhost:5173/results');

    // Переключаемся на квартальный режим
    await page.locator('select').selectOption('quarter');

    // Ищем блок предупреждений (может отсутствовать, если нет проблем)
    const warningsBlock = page.locator('.bg-yellow-50').filter({ hasText: 'Предупреждения' });

    // Если предупреждения есть, проверяем их структуру
    if (await warningsBlock.isVisible({ timeout: 2000 })) {
      await expect(warningsBlock.locator('text=Предупреждения')).toBeVisible();

      // Проверяем, что есть список предупреждений
      const warningList = warningsBlock.locator('ul li');
      const warningCount = await warningList.count();
      expect(warningCount).toBeGreaterThan(0);
    }
    // Если предупреждений нет - это тоже нормально
  });
});
