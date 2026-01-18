# Task 4.1: UI демонстрация оптимизации (BalanceOptimizer)

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** КРИТИЧНЫЙ (блокирует защиту диссертации)
**Время:** 3-4 часа
**Спринт:** Sprint 4 (UI & Export)

---

## Контекст

Backend полностью готов:
- ✅ `BalanceOptimizer` (формулы 2.20-2.23)
- ✅ API endpoint `/optimizer/balance`
- ✅ API client метод `balanceOptimize()`
- ✅ Экспорт (Excel, PDF)

**Проблема:** Нет UI для демонстрации оптимизации на защите

---

## Цель

Создать React-страницу для визуализации работы BalanceOptimizer с:
- Формой ввода параметров
- Таблицей сравнения сценариев
- Графиком сходимости
- Кнопками экспорта

---

## Задачи

### 1. Создать страницу BalanceOptimizationPage.tsx (3-4 часа)

**Файл:** `disser/frontend/src/pages/BalanceOptimization/BalanceOptimizationPage.tsx`

**Действие:** СОЗДАТЬ НОВЫЙ

**Структура:**

```tsx
import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { api } from '@/api/client';

export default function BalanceOptimizationPage() {
  const [params, setParams] = useState({
    land_area_ga: 12.5,
    density: 2.5,
    population: 6250,
    non_residential_ratio: 0.15,
  });

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleOptimize = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.balanceOptimize(params);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Ошибка оптимизации');
    } finally {
      setLoading(false);
    }
  };

  const handleExportExcel = () => {
    const queryParams = new URLSearchParams({
      land_area_ga: params.land_area_ga.toString(),
      density: params.density.toString(),
      population: params.population.toString(),
      non_residential_ratio: params.non_residential_ratio.toString(),
    });
    window.open(`/api/export/excel?${queryParams}`, '_blank');
  };

  const handleExportPDF = () => {
    const queryParams = new URLSearchParams({
      land_area_ga: params.land_area_ga.toString(),
      density: params.density.toString(),
      population: params.population.toString(),
      non_residential_ratio: params.non_residential_ratio.toString(),
    });
    window.open(`/api/export/pdf?${queryParams}`, '_blank');
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">
          Оптимизация площадей (формулы 2.20-2.23)
        </h1>
      </div>

      {/* Форма ввода */}
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Входные параметры</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <Label htmlFor="land_area_ga">Площадь участка (га)</Label>
            <Input
              id="land_area_ga"
              type="number"
              step="0.1"
              value={params.land_area_ga}
              onChange={(e) => setParams({ ...params, land_area_ga: parseFloat(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="density">Плотность застройки [1.0-5.0]</Label>
            <Input
              id="density"
              type="number"
              step="0.1"
              min="1.0"
              max="5.0"
              value={params.density}
              onChange={(e) => setParams({ ...params, density: parseFloat(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="population">Количество жителей</Label>
            <Input
              id="population"
              type="number"
              step="100"
              value={params.population}
              onChange={(e) => setParams({ ...params, population: parseInt(e.target.value) })}
            />
          </div>
          <div>
            <Label htmlFor="non_residential_ratio">Доля нежилой [0-0.5]</Label>
            <Input
              id="non_residential_ratio"
              type="number"
              step="0.01"
              min="0"
              max="0.5"
              value={params.non_residential_ratio}
              onChange={(e) => setParams({ ...params, non_residential_ratio: parseFloat(e.target.value) })}
            />
          </div>
        </div>
        <div className="mt-6">
          <Button
            onClick={handleOptimize}
            disabled={loading}
            className="w-full md:w-auto"
          >
            {loading ? 'Оптимизация...' : 'Запустить оптимизацию'}
          </Button>
        </div>
        {error && (
          <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-md text-red-700">
            {error}
          </div>
        )}
      </Card>

      {/* Результаты */}
      {result && (
        <>
          {/* Сравнение сценариев */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Сравнение сценариев</h2>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Показатель
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Базовый
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Оптимизированный
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Изменение
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  <tr className="bg-blue-50">
                    <td className="px-6 py-4 whitespace-nowrap font-medium">F_социальный</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.f_social.toFixed(4)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600 font-semibold">
                      {result.optimized_scenario.f_social.toFixed(4)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600 font-semibold">
                      +{result.improvement.percent.toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Образование (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.education.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.education.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{(((result.optimized_scenario.areas.education - result.base_scenario.areas.education) / result.base_scenario.areas.education) * 100).toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Медицина (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.medical.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.medical.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{(((result.optimized_scenario.areas.medical - result.base_scenario.areas.medical) / result.base_scenario.areas.medical) * 100).toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Спорт (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.sport.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.sport.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{(((result.optimized_scenario.areas.sport - result.base_scenario.areas.sport) / result.base_scenario.areas.sport) * 100).toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Розница (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.retail.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.retail.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{(((result.optimized_scenario.areas.retail - result.base_scenario.areas.retail) / result.base_scenario.areas.retail) * 100).toFixed(1)}%
                    </td>
                  </tr>
                  <tr>
                    <td className="px-6 py-4 whitespace-nowrap">Работа (м²)</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.base_scenario.areas.jobs.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{result.optimized_scenario.areas.jobs.toFixed(0)}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-green-600">
                      +{(((result.optimized_scenario.areas.jobs - result.base_scenario.areas.jobs) / result.base_scenario.areas.jobs) * 100).toFixed(1)}%
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </Card>

          {/* График сходимости */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">График сходимости</h2>
            <div className="bg-gray-50 p-4 rounded-lg">
              <div className="h-64 flex items-center justify-center">
                <div className="text-center">
                  <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
                  </svg>
                  <p className="mt-2 text-sm text-gray-500">
                    График F_социальный по итерациям
                  </p>
                  <p className="text-xs text-gray-400 mt-1">
                    Итераций: {result.algorithm.total_iterations}, сходимость: {result.algorithm.convergence_achieved ? 'достигнута' : 'не достигнута'}
                  </p>
                </div>
              </div>
            </div>
          </Card>

          {/* Информация об алгоритме */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Информация об алгоритме</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-medium mb-2">Параметры</h3>
                <dl className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Итераций выполнено:</dt>
                    <dd className="font-medium">{result.algorithm.total_iterations}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Сходимость:</dt>
                    <dd className="font-medium">
                      {result.algorithm.convergence_achieved ? (
                        <span className="text-green-600">Достигнута</span>
                      ) : (
                        <span className="text-yellow-600">Не достигнута</span>
                      )}
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-gray-600">Улучшение F_соц:</dt>
                    <dd className="font-medium text-green-600">+{result.improvement.percent.toFixed(1)}%</dd>
                  </div>
                </dl>
              </div>
              <div>
                <h3 className="font-medium mb-2">Ранги и коэффициенты (K_i = 1/R_i)</h3>
                <dl className="space-y-2 text-sm">
                  {Object.entries(result.algorithm.ranks).map(([key, rank]) => (
                    <div key={key} className="flex justify-between">
                      <dt className="text-gray-600">{key}:</dt>
                      <dd className="font-medium">
                        Ранг {rank as number}, K = {result.algorithm.priority_coefficients[key].toFixed(3)}
                      </dd>
                    </div>
                  ))}
                </dl>
              </div>
            </div>
          </Card>

          {/* Кнопки экспорта */}
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Экспорт результатов</h2>
            <div className="flex flex-wrap gap-4">
              <Button onClick={handleExportExcel} variant="outline">
                Скачать Excel (.xlsx)
              </Button>
              <Button onClick={handleExportPDF} variant="outline">
                Скачать PDF (.pdf)
              </Button>
            </div>
            <p className="mt-4 text-sm text-gray-500">
              Экспорт включает: сравнение сценариев, график сходимости, информацию об алгоритме
            </p>
          </Card>
        </>
      )}

      {/* Пустое состояние */}
      {!result && !loading && (
        <Card className="p-12 text-center">
          <div className="text-gray-400 mb-4">
            <svg className="mx-auto h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">Готово к оптимизации</h3>
          <p className="text-gray-500">
            Введите параметры и нажмите "Запустить оптимизацию"
          </p>
        </Card>
      )}
    </div>
  );
}
```

**Примечания:**
- Используются существующие UI компоненты (`Card`, `Input`, `Button`, `Label`)
- Простая таблица сравнения (без дополнительных библиотек)
- Заглушка для графика (можно улучшить с Recharts позже)
- Кнопки экспорта открывают API endpoints в новой вкладке
- Responsive дизайн (grid, flex)

---

### 2. Обновить роутер (5 минут)

**Файл:** `disser/frontend/src/routes/router.tsx`

**Действие:** ДОБАВИТЬ маршрут

**Текущее содержимое:**
```typescript
import OptimizationPage from '@/pages/Optimization/OptimizationPage';

// ...

{
  path: 'optimization',
  element: <OptimizationPage />,
},
```

**Добавить ПОСЛЕ существующего маршрута:**
```typescript
import BalanceOptimizationPage from '@/pages/BalanceOptimization/BalanceOptimizationPage';

// ...

{
  path: 'optimization',
  element: <OptimizationPage />,  // Старая финансовая оптимизация
},
{
  path: 'balance-optimization',
  element: <BalanceOptimizationPage />,  // Новая оптимизация площадей
},
```

**Результат:**
- `/optimization` → старая страница (финансовая оптимизация)
- `/balance-optimization` → новая страница (BalanceOptimizer)

---

### 3. Обновить меню (опционально, 5 минут)

**Файл:** `disser/frontend/src/components/layout/Sidebar.tsx`

**Действие:** ДОБАВИТЬ пункт меню

**Найти секцию навигации и добавить:**
```tsx
<NavLink to="/balance-optimization" className={...}>
  Оптимизация площадей
</NavLink>
```

**Или если используется иконка:**
```tsx
<NavLink to="/balance-optimization">
  <svg>...</svg>
  <span>Оптимизация площадей (2.20-2.23)</span>
</NavLink>
```

---

## Критерии приемки

### Функциональные
- [ ] Страница `/balance-optimization` открывается
- [ ] Форма ввода (4 параметра) работает
- [ ] Кнопка "Запустить оптимизацию" вызывает API
- [ ] Результаты отображаются после оптимизации
- [ ] Таблица сравнения показывает базовый vs оптимизированный
- [ ] Показывается улучшение F_соц в процентах
- [ ] Отображается информация об алгоритме (итерации, ранги, коэффициенты)
- [ ] Кнопка "Экспорт Excel" скачивает .xlsx файл
- [ ] Кнопка "Экспорт PDF" скачивает .pdf файл
- [ ] Обработка ошибок (показ сообщений)
- [ ] Loading состояние во время оптимизации

### Технические
- [ ] TypeScript без ошибок
- [ ] ESLint без ошибок
- [ ] Responsive дизайн (desktop, tablet, mobile)
- [ ] Используются существующие UI компоненты
- [ ] Код читаемый, с комментариями
- [ ] Нет дублирования кода

### UX
- [ ] Понятные названия полей
- [ ] Валидация ввода (min, max, step)
- [ ] Пустое состояние (когда нет результатов)
- [ ] Loading индикатор
- [ ] Сообщения об ошибках
- [ ] Цветовая индикация улучшений (зеленый для положительных)

---

## Тестирование

### Ручное тестирование

**1. Базовый сценарий:**
```
Параметры:
  land_area_ga: 12.5
  density: 2.5
  population: 6250
  non_residential_ratio: 0.15

Ожидаемый результат:
  Base F_social: ~0.426
  Optimized F_social: ~0.582
  Improvement: ~36.6%
  Iterations: 20-25
```

**2. Малая площадь:**
```
Параметры:
  land_area_ga: 5.0
  density: 1.5
  population: 2500

Ожидаемый результат:
  Optimization successful
  Lower improvement %
```

**3. Большая площадь:**
```
Параметры:
  land_area_ga: 25.0
  density: 3.5
  population: 15000

Ожидаемый результат:
  Optimization successful
  Higher absolute values
```

**4. Граничные значения:**
```
Параметры:
  density: 1.0 (min)
  density: 5.0 (max)
  non_residential_ratio: 0 (min)
  non_residential_ratio: 0.5 (max)

Ожидаемый результат:
  No errors, valid results
```

**5. Экспорт:**
```
Нажать "Экспорт Excel"
  → Скачивается optimization_result.xlsx
  → Открывается в Excel

Нажать "Экспорт PDF"
  → Скачивается optimization_result.pdf
  → Открывается в PDF reader
```

---

## Примечания

### Существующие компоненты для переиспользования

**UI компоненты (из `components/ui/`):**
- ✅ `Card` — карточки с тенью
- ✅ `Input` — поля ввода
- ✅ `Button` — кнопки
- ✅ `Label` — метки полей

**Стилизация:**
- Используется Tailwind CSS (className)
- Consistent с существующим дизайном
- Responsive grid/flex

**API:**
- `api.balanceOptimize()` — уже реализован
- Endpoints экспорта — работают

### Улучшения (опционально, после основной реализации)

**График сходимости (Recharts):**
```tsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

<LineChart width={800} height={300} data={result.iterations}>
  <CartesianGrid strokeDasharray="3 3" />
  <XAxis dataKey="iteration" label="Итерация" />
  <YAxis label="F_социальный" />
  <Tooltip />
  <Legend />
  <Line type="monotone" dataKey="f_social" stroke="#10b981" strokeWidth={2} />
</LineChart>
```

**Анимации:**
- Smooth transitions при появлении результатов
- Loading spinner

**Дополнительные метрики:**
- Использование земли (% от площади)
- Стоимость оптимизации (если доступна)

---

## Интеграция с backend

**API endpoint:** `POST /api/optimizer/balance`

**Запрос:**
```typescript
{
  land_area_ga: 12.5,
  density: 2.5,
  population: 6250,
  non_residential_ratio: 0.15
}
```

**Ответ:**
```typescript
{
  base_scenario: {
    name: "Базовый",
    f_social: 0.4264,
    areas: {
      education: 1200.00,
      medical: 800.00,
      sport: 1500.00,
      retail: 2500.00,
      jobs: 3000.00
    },
    total_area_used: 9000.00,
    land_use_percent: 7.20
  },
  optimized_scenario: {
    name: "Оптимизированный",
    f_social: 0.5821,
    areas: {
      education: 1400.00,
      medical: 950.00,
      sport: 1700.00,
      retail: 2500.00,
      jobs: 3200.00
    },
    total_area_used: 10750.00,
    land_use_percent: 8.60
  },
  improvement: {
    absolute: 0.1557,
    percent: 36.52
  },
  algorithm: {
    total_iterations: 23,
    convergence_achieved: true,
    ranks: {
      education: 1,
      medical: 2,
      sport: 3,
      retail: 4,
      jobs: 5
    },
    priority_coefficients: {
      education: 1.000,
      medical: 0.500,
      sport: 0.333,
      retail: 0.250,
      jobs: 0.200
    }
  },
  iterations: [
    { iteration: 0, f_social: 0.4264, total_area: 9000 },
    { iteration: 1, f_social: 0.4451, total_area: 9100 },
    // ... 21 more
    { iteration: 23, f_social: 0.5821, total_area: 10750 }
  ]
}
```

---

## Время выполнения

| Этап | Время |
|------|-------|
| Создание файла страницы | 2-3 часа |
| Тестирование UI | 30 минут |
| Обновление роутера | 5 минут |
| Обновление меню | 5 минут |
| Исправление багов | 30 минут |
| **ИТОГО** | **3-4 часа** |

---

## Приоритет

**КРИТИЧНЫЙ** — без этой страницы невозможно продемонстрировать оптимизацию на защите диссертации

---

## Связанные файлы

**Backend (готовы):**
- `backend/api/routes_optimizer.py` ✅
- `backend/modules/optimizer/balance_optimizer.py` ✅

**Frontend (готовы):**
- `frontend/src/api/client.ts` ✅

**Frontend (требуют работы):**
- `frontend/src/pages/BalanceOptimization/BalanceOptimizationPage.tsx` ❌
- `frontend/src/routes/router.tsx` ❌
- `frontend/src/components/layout/Sidebar.tsx` (опционально) ⚠️

---

## Результат выполнения

После выполнения задачи:
- ✅ Страница `/balance-optimization` работает
- ✅ Можно ввести параметры и запустить оптимизацию
- ✅ Отображаются результаты (таблица, метрики, алгоритм)
- ✅ Работает экспорт в Excel и PDF
- ✅ Проект готов к защите диссертации на 100%

---

**Архитектор:** AI Architect
**Дата:** 2025-11-19
**Статус:** READY TO IMPLEMENT
**Приоритет:** КРИТИЧНЫЙ

