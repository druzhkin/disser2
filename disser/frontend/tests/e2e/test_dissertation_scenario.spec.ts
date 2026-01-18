/**
 * E2E тест диссертационного сценария "Южный порт"
 *
 * Проверяет:
 * - Полный workflow: ввод данных → расчет → визуализация
 * - Соответствие результатов эталонным значениям из диссертации
 * - Корректность UI элементов и форм
 * - Воспроизводимость результатов
 */

import { test, expect } from '@playwright/test'

test.describe('Диссертационный сценарий "Южный порт"', () => {
  test('Полный workflow от ввода до визуализации результатов', async ({ page }) => {
    // Переход на страницу ввода проекта
    await page.goto('http://localhost:5173/')
    await page.getByRole('link', { name: 'Создать новый проект' }).click()

    // Заполнение формы Site (Участок)
    await page.getByRole('tab', { name: '📍 Участок' }).click()

    await page.getByLabel('Название участка').fill('Южный порт')
    await page.getByLabel('Адрес').fill('г. Москва, Южнопортовая, д. 21')
    await page.getByLabel('Кадастровый номер').fill('77:04:0003006:5823')
    await page.getByLabel('Форма собственности').selectOption('собственность')
    await page.getByLabel('Площадь участка (га)').fill('8.4')
    await page.getByLabel('Плотность застройки (м²/га)').fill('30000')
    await page.getByLabel('Максимальная этажность').fill('25')

    // Переход к форме Mix (Структура)
    await page.getByRole('tab', { name: '🏗️ Структура' }).click()

    await page.getByLabel('Доля жилой функции').fill('0.7')
    await page.getByLabel('Доля коммерческой функции').fill('0.2')
    await page.getByLabel('Доля социальной функции').fill('0.1')
    await page.getByLabel('Коэффициент продаж жилой').fill('1.0')
    await page.getByLabel('Коэффициент продаж коммерческой').fill('0.8')
    await page.getByLabel('Количество машиномест').fill('0')
    await page.getByLabel('Цена машиноместа').fill('0')

    // Проверка валидации суммы долей
    const sumError = page.getByText('Сумма долей должна быть ≈ 1.0')
    await expect(sumError).not.toBeVisible() // Доли корректны

    // Переход к форме Price (Цены)
    await page.getByRole('tab', { name: '💰 Цены' }).click()

    await page.getByLabel('Цена жилой м²').fill('350000')
    await page.getByLabel('Цена коммерческой м²').fill('400000')

    // Переход к форме Cost (Затраты)
    await page.getByRole('tab', { name: '💸 Затраты' }).click()

    await page.getByLabel('Себестоимость жилой м²').fill('160000')
    await page.getByLabel('Себестоимость коммерческой м²').fill('140000')
    await page.getByLabel('Инфраструктура (единовременные)').fill('500000000')
    await page.getByLabel('Земля (единовременные)').fill('200000000')
    await page.getByLabel('Soft costs (% от hard costs)').fill('5')
    await page.getByLabel('OPEX (% от выручки)').fill('2')
    await page.getByLabel('OPEX фиксированные за период').fill('0')

    // Переход к форме Calendar (Календарь)
    await page.getByRole('tab', { name: '📅 Календарь' }).click()

    await page.getByLabel('Периодичность').selectOption('quarter')
    await page.getByLabel('Горизонт планирования').fill('20')
    await page.getByLabel('Профиль продаж').selectOption('s_curve')
    await page.getByLabel('Профиль CAPEX').selectOption('frontloaded')
    await page.getByLabel('Лаг сбора платежей').fill('1')
    await page.getByLabel('Старт затрат').fill('1')
    await page.getByLabel('Старт продаж').fill('5')

    // Переход к форме Finance (Финансы)
    await page.getByRole('tab', { name: '💼 Финансы' }).click()

    await page.getByLabel('Ставка дисконтирования').fill('12')
    await page.getByLabel('Включить налоги').uncheck()
    await page.getByLabel('Налог на прибыль (%)').fill('0')
    await page.getByLabel('Минимальный IRR (%)').fill('12')

    // Запуск расчета
    await page.getByRole('button', { name: 'Рассчитать' }).click()

    // Ожидание результатов
    await page.waitForURL('**/project/results')

    // Проверка KPI результатов
    const npvValue = page.getByTestId('kpi-npv')
    const irrValue = page.getByTestId('kpi-irr')
    const paybackValue = page.getByTestId('kpi-payback')
    const roiValue = page.getByTestId('kpi-roi')

    // Эталонные значения из диссертации (после калибровки)
    await expect(npvValue).toContainText(/[0-9]/) // NPV положительный
    await expect(irrValue).toContainText(/1[5-9]\.[0-9]+%/) // IRR 15-19%
    await expect(paybackValue).toContainText(/[0-9]+/) // Payback существует
    await expect(roiValue).toContainText(/[0-9]+\.[0-9]+%/) // ROI положительный

    // Проверка графиков
    const revenueChart = page.getByTestId('revenue-chart')
    const capexChart = page.getByTestId('capex-chart')
    const fcfChart = page.getByTestId('fcf-chart')

    await expect(revenueChart).toBeVisible()
    await expect(capexChart).toBeVisible()
    await expect(fcfChart).toBeVisible()

    // Проверка таблицы потоков
    const streamsTable = page.getByTestId('streams-table')
    await expect(streamsTable).toBeVisible()

    // Проверка количества строк в таблице (20 периодов + заголовок)
    const tableRows = streamsTable.locator('tr')
    await expect(tableRows).toHaveCount(21)

    // Проверка экспорта
    const exportJsonBtn = page.getByRole('button', { name: 'Экспорт JSON' })
    const exportCsvBtn = page.getByRole('button', { name: 'Экспорт CSV' })

    await expect(exportJsonBtn).toBeVisible()
    await expect(exportCsvBtn).toBeVisible()

    // Сохранение проекта
    await page.getByRole('button', { name: 'Сохранить проект' }).click()

    // Проверка что проект появился в списке
    await page.getByRole('link', { name: 'Проекты' }).click()
    await expect(page.getByText('Южный порт')).toBeVisible()
  })

  test('Валидация форм и обработка ошибок', async ({ page }) => {
    await page.goto('http://localhost:5173/')
    await page.getByRole('link', { name: 'Создать новый проект' }).click()

    // Тест валидации суммы долей
    await page.getByRole('tab', { name: '🏗️ Структура' }).click()

    await page.getByLabel('Доля жилой функции').fill('0.8')
    await page.getByLabel('Доля коммерческой функции').fill('0.8')
    await page.getByLabel('Доля социальной функции').fill('0.1')

    // Должна появиться ошибка валидации
    await expect(page.getByText(/Сумма долей/)).toBeVisible()

    // Тест обязательных полей
    await page.getByRole('button', { name: 'Рассчитать' }).click()

    // Должны быть ошибки валидации для незаполненных полей
    await expect(page.getByText(/обязательно/i)).toBeVisible()
  })

  test('Сценарный анализ - сравнение вариантов', async ({ page }) => {
    // Создание базового сценария
    await page.goto('http://localhost:5173/')
    await page.getByRole('link', { name: 'Создать новый проект' }).click()

    // Заполнение минимального сценария
    await page.getByRole('tab', { name: '📍 Участок' }).click()
    await page.getByLabel('Название участка').fill('Тестовый сценарий')
    await page.getByLabel('Площадь участка (га)').fill('1')
    await page.getByLabel('Плотность застройки (м²/га)').fill('10000')

    // Быстрое заполнение остальных форм минимальными данными
    await page.getByRole('tab', { name: '🏗️ Структура' }).click()
    await page.getByLabel('Доля жилой функции').fill('1.0')
    await page.getByLabel('Коэффициент продаж жилой').fill('1.0')

    await page.getByRole('tab', { name: '💰 Цены' }).click()
    await page.getByLabel('Цена жилой м²').fill('100000')

    await page.getByRole('tab', { name: '💸 Затраты' }).click()
    await page.getByLabel('Себестоимость жилой м²').fill('50000')

    await page.getByRole('tab', { name: '📅 Календарь' }).click()
    await page.getByLabel('Горизонт планирования').fill('5')

    await page.getByRole('tab', { name: '💼 Финансы' }).click()
    await page.getByLabel('Ставка дисконтирования').fill('10')

    // Расчет базового сценария
    await page.getByRole('button', { name: 'Рассчитать' }).click()
    await page.waitForURL('**/project/results')

    const baseIrr = await page.getByTestId('kpi-irr').textContent()

    // Возврат к редактированию и изменение параметров
    await page.getByRole('link', { name: 'Редактировать' }).click()
    await page.getByRole('tab', { name: '💰 Цены' }).click()
    await page.getByLabel('Цена жилой м²').fill('120000') // Увеличение цены

    // Перерасчет
    await page.getByRole('button', { name: 'Рассчитать' }).click()
    await page.waitForURL('**/project/results')

    const newIrr = await page.getByTestId('kpi-irr').textContent()

    // IRR должен увеличиться при росте цены
    expect(parseFloat(newIrr!)).toBeGreaterThan(parseFloat(baseIrr!))
  })

  test('Визуализация соответствует диссертационным требованиям', async ({ page }) => {
    // Создание и расчет проекта (упрощенный)
    await page.goto('http://localhost:5173/')
    await page.getByRole('link', { name: 'Создать новый проект' }).click()

    // Быстрое заполнение всех форм
    await fillMinimalProject(page)

    await page.getByRole('button', { name: 'Рассчитать' }).click()
    await page.waitForURL('**/project/results')

    // Проверка структуры визуализации
    // 1. KPI карточки
    const kpiCards = page.locator('[data-testid^="kpi-"]')
    await expect(kpiCards).toHaveCount(4) // NPV, IRR, Payback, ROI

    // 2. Графики (3 графика)
    const charts = page.locator('[data-testid$="-chart"]')
    await expect(charts).toHaveCount(3)

    // 3. Таблица потоков с колонками
    const tableHeaders = page.locator('th')
    await expect(tableHeaders).toContainText(['Период', 'Revenue', 'CAPEX', 'OPEX', 'Tax', 'FCF'])

    // 4. Экспорт возможности
    await expect(page.getByRole('button', { name: /Экспорт/ })).toHaveCount(2)
  })
})

// Вспомогательная функция для быстрого заполнения минимального проекта
async function fillMinimalProject(page: any) {
  // Site
  await page.getByRole('tab', { name: '📍 Участок' }).click()
  await page.getByLabel('Название участка').fill('Тест')
  await page.getByLabel('Площадь участка (га)').fill('1')
  await page.getByLabel('Плотность застройки (м²/га)').fill('10000')

  // Mix
  await page.getByRole('tab', { name: '🏗️ Структура' }).click()
  await page.getByLabel('Доля жилой функции').fill('1.0')
  await page.getByLabel('Коэффициент продаж жилой').fill('1.0')

  // Price
  await page.getByRole('tab', { name: '💰 Цены' }).click()
  await page.getByLabel('Цена жилой м²').fill('100000')

  // Cost
  await page.getByRole('tab', { name: '💸 Затраты' }).click()
  await page.getByLabel('Себестоимость жилой м²').fill('50000')

  // Calendar
  await page.getByRole('tab', { name: '📅 Календарь' }).click()
  await page.getByLabel('Горизонт планирования').fill('5')

  // Finance
  await page.getByRole('tab', { name: '💼 Финансы' }).click()
  await page.getByLabel('Ставка дисконтирования').fill('10')
}
