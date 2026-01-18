import { test, expect } from '@playwright/test';

test.describe('Полный пользовательский путь КРТ v2.0', () => {
  test('Комплексный сценарий анализа КРТ', async ({ page }) => {
    // Переходим на страницу карт
    await page.goto('http://localhost:5173/map');

    // Ожидаем загрузки карты
    await page.waitForSelector('.leaflet-container', { timeout: 10000 });

    // Кликаем по карте (примерные координаты Москвы)
    await page.locator('.leaflet-container').click({
      position: { x: 200, y: 200 }
    });

    // Проверяем, что координаты появились
    await expect(page.locator('text=Координаты:')).toBeVisible();

    // Вводим кадастровый номер
    await page.fill('input[placeholder="77:04:0003006:5823"]', '77:04:0003006:5823');

    // Нажимаем "Найти участок"
    await page.click('text=Найти участок');

    // Проверяем, что координаты обновились
    await expect(page.locator('text=Координаты:')).toBeVisible();

    // Нажимаем "Загрузить окружение"
    await page.click('text=Загрузить окружение');

    // Ожидаем загрузки объектов инфраструктуры
    await page.waitForTimeout(1000);

    // Проверяем, что появились объекты инфраструктуры
    const infrastructureCount = await page.locator('.space-y-1 .p-2').count();
    expect(infrastructureCount).toBeGreaterThanOrEqual(3);

    // Переходим на страницу нового проекта
    await page.goto('http://localhost:5173/project/input');

    // Заполняем базовую информацию об участке
    await page.fill('input[placeholder="Название участка"]', 'Тестовый участок');
    await page.fill('input[placeholder="Адрес участка"]', 'Москва, Красная площадь');

    // Вводим кадастровый номер
    await page.fill('input[placeholder="77:04:0003006:5823"]', '77:04:0003006:5823');

    // Указываем площадь
    await page.fill('input[placeholder="8.4"]', '8.4');

    // Нажимаем "Рассчитать"
    await page.click('text=Рассчитать');

    // Ожидаем результатов
    await page.waitForURL('**/project/results', { timeout: 10000 });

    // Проверяем наличие KPI
    await expect(page.locator('text=Чистая приведенная стоимость')).toBeVisible();
    await expect(page.locator('text=Внутренняя норма доходности')).toBeVisible();
    await expect(page.locator('text=Срок окупаемости')).toBeVisible();

    // Проверяем наличие индекса привлекательности участка
    await expect(page.locator('text=Индекс привлекательности участка')).toBeVisible();

    // Проверяем наличие таблицы дефицитов
    await expect(page.locator('text=Дефициты инфраструктуры')).toBeVisible();

    // Проверяем наличие хотя бы одного дефицита
    const deficitItems = await page.locator('.space-y-1 .flex').count();
    expect(deficitItems).toBeGreaterThan(0);

    // Проверяем наличие рекомендаций
    const recommendationsSection = page.locator('text=💡 Рекомендации');
    await expect(recommendationsSection).toBeVisible();

    // Нажимаем "Оптимизация инфраструктуры"
    await page.click('text=Оптимизация инфраструктуры');

    // Ожидаем завершения оптимизации
    await page.waitForTimeout(2000);

    // Проверяем, что появился результат оптимизации
    // (алерт или модальное окно - зависит от реализации)
    const optimizationResult = page.locator('text=оптимизации').first();
    await expect(optimizationResult).toBeVisible();

    // Проверяем, что IRR >= 12% (если оптимизация успешна)
    const irrText = await page.locator('text=IRR').first().textContent();
    if (irrText) {
      const irrMatch = irrText.match(/(\d+\.?\d*)%/);
      if (irrMatch) {
        const irrValue = parseFloat(irrMatch[1]);
        expect(irrValue).toBeGreaterThanOrEqual(12);
      }
    }

    // Финальная проверка - все основные элементы интерфейса присутствуют
    await expect(page.locator('text=Результаты расчёта')).toBeVisible();
    await expect(page.locator('text=🏗️ Инфраструктурная обеспеченность')).toBeVisible();
    await expect(page.locator('text=📈 Графики')).toBeVisible();
  });

  test('Навигация между разделами', async ({ page }) => {
    // Переходим на главную
    await page.goto('http://localhost:5173/');

    // Проверяем наличие навигации
    await expect(page.locator('text=Главная')).toBeVisible();
    await expect(page.locator('text=Карта')).toBeVisible();
    await expect(page.locator('text=Онтология')).toBeVisible();

    // Переходим на карту
    await page.click('text=Карта');
    await page.waitForURL('**/map');
    await expect(page.locator('text=Карта и инфраструктура')).toBeVisible();

    // Переходим в онтологию
    await page.click('text=Онтология');
    await page.waitForURL('**/ontology');
    await expect(page.locator('text=Онтология территории')).toBeVisible();

    // Проверяем наличие элементов онтологии
    await expect(page.locator('text=Узлы онтологии')).toBeVisible();
    await expect(page.locator('text=Связи между узлами')).toBeVisible();
  });

  test('Форма весов МАИ', async ({ page }) => {
    // Переходим на страницу проекта
    await page.goto('http://localhost:5173/project/input');

    // Переходим на вкладку МАИ
    await page.click('text=⚖️ МАИ');

    // Проверяем наличие формы весов
    await expect(page.locator('text=Весовые коэффициенты МАИ')).toBeVisible();

    // Проверяем наличие полей весов
    await expect(page.locator('text=Локационная привлекательность')).toBeVisible();
    await expect(page.locator('text=Аттрактивность окружения')).toBeVisible();
    await expect(page.locator('text=Нормативная обеспеченность')).toBeVisible();

    // Проверяем начальные значения
    const locInput = page.locator('input[name="loc"]');
    const attrInput = page.locator('input[name="attr"]');
    const normInput = page.locator('input[name="norm"]');

    await expect(locInput).toHaveValue('0.4');
    await expect(attrInput).toHaveValue('0.4');
    await expect(normInput).toHaveValue('0.2');

    // Изменяем веса
    await locInput.fill('0.5');
    await attrInput.fill('0.3');
    await normInput.fill('0.2');

    // Проверяем сумму весов
    await expect(page.locator('text=Сумма весов')).toContainText('1.000');

    // Сохраняем веса
    await page.click('text=Сохранить весовые коэффициенты');

    // Проверяем, что веса сохранены (нет ошибок валидации)
    await expect(page.locator('text=Сумма весов')).toContainText('1.000');
  });

  test('Экспорт результатов', async ({ page }) => {
    // Переходим на страницу результатов (предполагаем, что есть сохраненные результаты)
    await page.goto('http://localhost:5173/project/results');

    // Проверяем наличие кнопок экспорта
    await expect(page.locator('text=Экспорт JSON')).toBeVisible();
    await expect(page.locator('text=Экспорт CSV')).toBeVisible();
    await expect(page.locator('text=Сохранить проект')).toBeVisible();

    // Проверяем возможность клика по кнопкам экспорта
    await expect(page.locator('text=Экспорт JSON')).toBeEnabled();
    await expect(page.locator('text=Экспорт CSV')).toBeEnabled();
  });
});
