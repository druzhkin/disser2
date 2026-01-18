# Аудит фронтенда — Отчет архитектора

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Статус:** ⚠️ КРИТИЧНАЯ ПРОБЛЕМА ОБНАРУЖЕНА

---

## Executive Summary

**Фронтенд СУЩЕСТВУЕТ**, но использует **СТАРУЮ логику оптимизации**!

**Проблема:** `OptimizationPage.tsx` работает с финансовой оптимизацией (NPV/IRR), а НЕ с `BalanceOptimizer` (формулы 2.20-2.23 из диссертации).

---

## Что есть сейчас

### ✅ Структура фронтенда (хорошая)

```
frontend/src/
├── pages/
│   ├── Dashboard/
│   ├── Projects/
│   ├── ProjectWizard/
│   ├── Results/
│   ├── Optimization/         ← ЕСТЬ, но НЕПРАВИЛЬНАЯ
│   │   └── OptimizationPage.tsx
│   └── Maps/
├── components/
│   ├── forms/ (7 форм)
│   ├── charts/ (3 графика)
│   ├── layout/ (Shell, Header, Sidebar)
│   └── SiteSurroundingsEditor.tsx
├── api/
│   └── client.ts             ← API клиент
├── routes/
│   └── router.tsx            ← Роутинг
└── store/
    └── projectStore.ts
```

**Оценка структуры:** ⭐⭐⭐⭐⭐ (отличная архитектура)

---

## ⚠️ Критичная проблема

### OptimizationPage.tsx использует СТАРУЮ логику

**Текущая реализация (строки 17-28):**

```tsx
const handleOptimize = async () => {
  setIsOptimizing(true);
  try {
    const result = await runOptimize({ targets, weights });  // ← СТАРЫЙ API
    setOptimizeResult(result);
  } catch (error) {
    console.error('Optimization failed:', error);
  }
};
```

**Что НЕ ТАК:**

1. ❌ Вызывает `runOptimize()` — это финансовая оптимизация (NPV/IRR)
2. ❌ Параметры: `targets.irrMinAnnual`, `targets.npvMin` — это НЕ из диссертации
3. ❌ Результат: `kpiBefore`, `kpiAfter` — финансовые KPI
4. ❌ НЕТ параметров: `land_area_ga`, `density`, `population`
5. ❌ НЕТ результатов: F_соц, базовый vs оптимизированный сценарий
6. ❌ НЕТ графика сходимости (F_соц по итерациям)

**API клиент (client.ts строка 41-44):**

```ts
optimize: async (request: any): Promise<any> => {
  const response = await client.post('/finance/optimize', request);  // ← СТАРЫЙ ENDPOINT
  return response.data;
},
```

**Endpoint `/finance/optimize`** — это СТАРАЯ финансовая оптимизация, НЕ `BalanceOptimizer`!

---

## Что нужно для диссертации

### ✅ BalanceOptimizer (формулы 2.20-2.23)

**Правильный API endpoint:**

```
POST /api/optimizer/balance

Параметры:
- land_area_ga: float
- density: float
- population: int
- non_residential_ratio: float = 0.15
```

**Правильный результат:**

```json
{
  "base_scenario": {
    "f_social": 0.426,
    "areas": {"education": 1200, "medical": 800, "sport": 1500, ...}
  },
  "optimized_scenario": {
    "f_social": 0.582,
    "areas": {"education": 1400, "medical": 950, "sport": 1700, ...}
  },
  "improvement": {
    "absolute": 0.156,
    "percent": 36.6
  },
  "iterations": [
    {"iteration": 0, "f_social": 0.426},
    {"iteration": 1, "f_social": 0.445},
    ...
  ]
}
```

---

## Решение проблемы

### Вариант A: Создать новую страницу (РЕКОМЕНДУЮ)

**Файл:** `pages/BalanceOptimization/BalanceOptimizationPage.tsx`

**Преимущества:**
- ✅ Не ломает существующую OptimizationPage
- ✅ Можно оставить обе оптимизации (финансовую + социальную)
- ✅ Чистая архитектура

**Недостатки:**
- Нужен новый маршрут в роутере

---

### Вариант B: Заменить OptimizationPage

**Файл:** Переписать `pages/Optimization/OptimizationPage.tsx`

**Преимущества:**
- ✅ Используется существующий маршрут `/optimization`
- ✅ Нет дублирования

**Недостатки:**
- ❌ Ломается старая логика (если она используется)
- ❌ Нужно удалить старый код

---

### Вариант C: Вкладки (финансовая + социальная)

**Файл:** Обновить `pages/Optimization/OptimizationPage.tsx` с вкладками

**Преимущества:**
- ✅ Две оптимизации в одном месте
- ✅ Удобная навигация

**Недостатки:**
- ❌ Сложнее реализация
- ❌ Больше кода

---

## Рекомендация архитектора

### 🎯 Вариант A: Создать новую страницу

**Почему:**
1. Не ломаем существующую функциональность
2. Чистая архитектура
3. Можно показать обе оптимизации на защите

**Что создать:**

1. **Backend:**
   - `backend/api/routes_optimizer.py` (endpoint `/optimizer/balance`)

2. **Frontend:**
   - `pages/BalanceOptimization/BalanceOptimizationPage.tsx`
   - Обновить `api/client.ts` (добавить `balanceOptimize()`)
   - Обновить `routes/router.tsx` (добавить `/balance-optimization`)

3. **UI компоненты (переиспользовать существующие):**
   - Формы из `components/forms/`
   - Карточки из `components/ui/card.tsx`
   - Графики (добавить новый для сходимости)

---

## Детальный план

### Шаг 1: Backend API (1 час)

**Файл:** `backend/api/routes_optimizer.py`

```python
@router.post("/optimizer/balance")
def optimize_balance(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
) -> Dict[str, Any]:
    optimizer = BalanceOptimizer(
        land_area_ga=land_area_ga,
        density=density,
        population=population,
        non_residential_ratio=non_residential_ratio,
    )
    result = optimizer.optimize()

    return {
        "base_scenario": {
            "name": result.base_scenario.name,
            "f_social": result.base_scenario.f_social,
            "areas": {
                "education": result.base_scenario.education_area,
                "medical": result.base_scenario.medical_area,
                "sport": result.base_scenario.sport_area,
            },
        },
        "optimized_scenario": {
            "name": result.optimized_scenario.name,
            "f_social": result.optimized_scenario.f_social,
            "areas": {
                "education": result.optimized_scenario.education_area,
                "medical": result.optimized_scenario.medical_area,
                "sport": result.optimized_scenario.sport_area,
            },
        },
        "improvement": {
            "absolute": result.f_social_improvement_abs,
            "percent": result.f_social_improvement_percent,
        },
        "algorithm": {
            "total_iterations": result.total_iterations,
            "convergence_achieved": result.convergence_achieved,
            "ranks": result.ranks,
            "priority_coefficients": result.priority_coefficients,
        },
        "iterations": [
            {
                "iteration": step.iteration,
                "f_social": step.f_social,
            }
            for step in result.iterations
        ],
    }
```

---

### Шаг 2: Frontend API клиент (15 минут)

**Файл:** `src/api/client.ts`

```ts
export const api = {
  // ... существующие методы

  balanceOptimize: async (params: {
    land_area_ga: number;
    density: number;
    population: number;
    non_residential_ratio?: number;
  }): Promise<any> => {
    const response = await client.post('/optimizer/balance', null, { params });
    return response.data;
  },
};
```

---

### Шаг 3: Frontend страница (3-4 часа)

**Файл:** `src/pages/BalanceOptimization/BalanceOptimizationPage.tsx`

**Структура:**

```tsx
export default function BalanceOptimizationPage() {
  const [params, setParams] = useState({
    land_area_ga: 12.5,
    density: 2.5,
    population: 6250,
    non_residential_ratio: 0.15,
  });
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleOptimize = async () => {
    setLoading(true);
    try {
      const data = await api.balanceOptimize(params);
      setResult(data);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1>Оптимизация площадей (формулы 2.20-2.23)</h1>

      {/* Форма ввода */}
      <Card>
        <Input label="Площадь (га)" value={params.land_area_ga} onChange={...} />
        <Input label="Плотность" value={params.density} onChange={...} />
        <Input label="Население" value={params.population} onChange={...} />
        <Button onClick={handleOptimize}>Оптимизировать</Button>
      </Card>

      {/* Результаты */}
      {result && (
        <>
          {/* Таблица сравнения */}
          <Card>
            <h2>Сравнение сценариев</h2>
            <ComparisonTable base={result.base_scenario} optimized={result.optimized_scenario} />
          </Card>

          {/* График сходимости */}
          <Card>
            <h2>График сходимости</h2>
            <ConvergenceChart data={result.iterations} />
          </Card>

          {/* Алгоритм */}
          <Card>
            <h2>Информация об алгоритме</h2>
            <AlgorithmInfo algorithm={result.algorithm} />
          </Card>

          {/* Кнопки экспорта */}
          <div>
            <Button onClick={() => downloadExcel(params)}>Экспорт в Excel</Button>
            <Button onClick={() => downloadPDF(params)}>Экспорт в PDF</Button>
          </div>
        </>
      )}
    </div>
  );
}
```

---

### Шаг 4: Роутинг (5 минут)

**Файл:** `src/routes/router.tsx`

```tsx
import BalanceOptimizationPage from '@/pages/BalanceOptimization/BalanceOptimizationPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Shell />,
    children: [
      // ... существующие маршруты
      {
        path: 'balance-optimization',
        element: <BalanceOptimizationPage />,
      },
    ],
  },
]);
```

---

### Шаг 5: Добавить в меню (5 минут)

**Файл:** `src/components/layout/Sidebar.tsx`

```tsx
<NavLink to="/balance-optimization">
  Оптимизация площадей
</NavLink>
```

---

## Итого

### Время реализации: 5-6 часов

| Этап | Время |
|------|-------|
| Backend API | 1 ч |
| Frontend API client | 15 мин |
| Frontend страница | 3-4 ч |
| Роутинг + меню | 10 мин |
| График сходимости | 30 мин |
| Тестирование | 30 мин |

---

## Критерии приемки

- [ ] Endpoint `/api/optimizer/balance` работает
- [ ] Новая страница `/balance-optimization` создана
- [ ] Форма ввода (4 параметра)
- [ ] Таблица сравнения (базовый vs оптимизированный)
- [ ] График сходимости (F_соц по итерациям)
- [ ] Кнопки экспорта (Excel, PDF)
- [ ] Добавлено в меню
- [ ] Нет linting ошибок

---

## Заключение

**Фронтенд нужно ДОПОЛНИТЬ, а не переделывать.**

**Текущая оценка фронтенда:**
- Архитектура: ⭐⭐⭐⭐⭐ (отличная)
- Компоненты: ⭐⭐⭐⭐⭐ (много готовых)
- Оптимизация: ⚠️ НЕПРАВИЛЬНАЯ (старая логика)

**После Task 4.1:**
- Архитектура: ⭐⭐⭐⭐⭐
- Компоненты: ⭐⭐⭐⭐⭐
- Оптимизация: ⭐⭐⭐⭐⭐ (правильная из диссертации)

---

**Рекомендация:** Создать новую страницу `BalanceOptimizationPage` с правильной логикой.

**Время:** 5-6 часов

**Статус:** CRITICAL для защиты диссертации

---

**Архитектор:** AI Architect
**Дата:** 2025-11-19

