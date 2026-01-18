# Task 2025-11-19: Sprint 4.1 — UI для демонстрации оптимизации

## Summary

Создать React-компонент для визуализации результатов оптимизации площадей (базовый vs оптимизированный сценарий).

**Цель:** Показать результаты работы BalanceOptimizer в удобном интерфейсе для демонстрации на защите диссертации.

## Analysis

### Требования

**Функциональность:**
- ✅ Форма ввода параметров (площадь, плотность, население)
- ✅ Кнопка "Оптимизировать"
- ✅ Таблица сравнения базового vs оптимизированного сценария
- ✅ Визуализация улучшения F_соц (график/индикатор)
- ✅ История итераций (график сходимости)
- ✅ Показ рангов и коэффициентов приоритетности

**Дизайн:**
- Использовать Datta Able template (как в проекте)
- Современный, чистый UI
- Адаптивная верстка

**Интеграция:**
- API endpoint: `POST /api/optimizer/balance` (нужно создать)
- Использовать `BalanceOptimizer` из backend

---

## Actions

### 1. Создать API endpoint

#### 1.1. Создать `backend/api/routes_optimizer.py` (если нет)

**Endpoint:**

```python
@router.post("/optimizer/balance")
def optimize_balance(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15,
    convergence_threshold: float = 0.001,
    max_iterations: int = 100,
    delta_s: float = 100.0,
    land_use_coeff: float = 0.7,
) -> Dict[str, Any]:
    """
    Оптимизация площадей по формулам 2.20-2.23.

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки [1.0, 5.0]
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]
        convergence_threshold: Порог сходимости ε
        max_iterations: Макс число итераций
        delta_s: Шаг увеличения площади (м²)
        land_use_coeff: Коэффициент использования земли

    Returns:
        Результат оптимизации с базовым и оптимизированным сценариями
    """
    try:
        optimizer = BalanceOptimizer(
            land_area_ga=land_area_ga,
            density=density,
            population=population,
            non_residential_ratio=non_residential_ratio,
            convergence_threshold=convergence_threshold,
            max_iterations=max_iterations,
            delta_s=delta_s,
            land_use_coeff=land_use_coeff,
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
                    "retail": result.base_scenario.retail_area,
                    "jobs": result.base_scenario.jobs_area,
                },
                "total_area_used": result.base_scenario.total_area_used,
                "land_use_percent": result.base_scenario.land_use_percent,
            },
            "optimized_scenario": {
                "name": result.optimized_scenario.name,
                "f_social": result.optimized_scenario.f_social,
                "areas": {
                    "education": result.optimized_scenario.education_area,
                    "medical": result.optimized_scenario.medical_area,
                    "sport": result.optimized_scenario.sport_area,
                    "retail": result.optimized_scenario.retail_area,
                    "jobs": result.optimized_scenario.jobs_area,
                },
                "total_area_used": result.optimized_scenario.total_area_used,
                "land_use_percent": result.optimized_scenario.land_use_percent,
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
                    "total_area": step.total_area_used,
                }
                for step in result.iterations
            ],
        }

    except Exception as exc:
        log.error(f"Optimization error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
```

---

### 2. Создать React компонент

#### 2.1. Создать `disser/frontend/src/components/OptimizerDemo.tsx`

**Структура компонента:**

```tsx
import React, { useState } from 'react';
import { Card, Button, Input, Table, Progress } from 'antd'; // или ваша UI библиотека

interface OptimizationParams {
  land_area_ga: number;
  density: number;
  population: number;
  non_residential_ratio: number;
}

interface OptimizationResult {
  base_scenario: Scenario;
  optimized_scenario: Scenario;
  improvement: {
    absolute: number;
    percent: number;
  };
  algorithm: {
    total_iterations: number;
    convergence_achieved: boolean;
    ranks: Record<string, number>;
    priority_coefficients: Record<string, number>;
  };
  iterations: IterationStep[];
}

const OptimizerDemo: React.FC = () => {
  const [params, setParams] = useState<OptimizationParams>({
    land_area_ga: 12.5,
    density: 2.5,
    population: 6250,
    non_residential_ratio: 0.15,
  });

  const [result, setResult] = useState<OptimizationResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleOptimize = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/optimizer/balance', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params),
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Optimization failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="optimizer-demo">
      {/* Форма ввода параметров */}
      <Card title="Параметры участка">
        <Input
          label="Площадь участка (га)"
          value={params.land_area_ga}
          onChange={(e) => setParams({ ...params, land_area_ga: parseFloat(e.target.value) })}
        />
        <Input
          label="Плотность застройки"
          value={params.density}
          onChange={(e) => setParams({ ...params, density: parseFloat(e.target.value) })}
        />
        <Input
          label="Количество жителей"
          value={params.population}
          onChange={(e) => setParams({ ...params, population: parseInt(e.target.value) })}
        />
        <Button onClick={handleOptimize} loading={loading}>
          Оптимизировать
        </Button>
      </Card>

      {/* Результаты */}
      {result && (
        <>
          {/* Сравнение сценариев */}
          <Card title="Сравнение сценариев">
            <Table
              dataSource={[
                {
                  key: 'base',
                  scenario: 'Базовый',
                  f_social: result.base_scenario.f_social,
                  education: result.base_scenario.areas.education,
                  medical: result.base_scenario.areas.medical,
                  sport: result.base_scenario.areas.sport,
                },
                {
                  key: 'optimized',
                  scenario: 'Оптимизированный',
                  f_social: result.optimized_scenario.f_social,
                  education: result.optimized_scenario.areas.education,
                  medical: result.optimized_scenario.areas.medical,
                  sport: result.optimized_scenario.areas.sport,
                },
              ]}
              columns={[
                { title: 'Сценарий', dataIndex: 'scenario' },
                { title: 'F_соц', dataIndex: 'f_social', render: (v) => v.toFixed(3) },
                { title: 'Образование (м²)', dataIndex: 'education', render: (v) => v.toFixed(0) },
                { title: 'Медицина (м²)', dataIndex: 'medical', render: (v) => v.toFixed(0) },
                { title: 'Спорт (м²)', dataIndex: 'sport', render: (v) => v.toFixed(0) },
              ]}
            />
          </Card>

          {/* Улучшение */}
          <Card title="Улучшение F_соц">
            <Progress
              percent={result.improvement.percent}
              format={(percent) => `+${percent}%`}
            />
            <p>Абсолютное: +{result.improvement.absolute.toFixed(3)}</p>
          </Card>

          {/* Алгоритм */}
          <Card title="Алгоритм оптимизации">
            <p>Итераций: {result.algorithm.total_iterations}</p>
            <p>Сходимость: {result.algorithm.convergence_achieved ? 'Да' : 'Нет'}</p>

            <h4>Ранги критериев:</h4>
            <ul>
              {Object.entries(result.algorithm.ranks).map(([key, rank]) => (
                <li key={key}>{key}: {rank}</li>
              ))}
            </ul>

            <h4>Коэффициенты приоритетности:</h4>
            <ul>
              {Object.entries(result.algorithm.priority_coefficients).map(([key, coeff]) => (
                <li key={key}>{key}: {coeff.toFixed(2)}</li>
              ))}
            </ul>
          </Card>

          {/* График сходимости */}
          <Card title="История итераций (график сходимости)">
            {/* Использовать recharts или другую библиотеку для графика */}
            <LineChart data={result.iterations} />
          </Card>
        </>
      )}
    </div>
  );
};

export default OptimizerDemo;
```

---

### 3. Добавить в роутинг

#### 3.1. Обновить `disser/frontend/src/App.tsx`

```tsx
import OptimizerDemo from '@/components/OptimizerDemo';

// Добавить маршрут
<Route path="/optimizer" element={<OptimizerDemo />} />
```

---

### 4. Создать тесты (опционально)

#### 4.1. Создать `backend/tests/test_api_optimizer.py`

**Тесты API endpoint:**

```python
def test_optimizer_endpoint_basic():
    """Базовый запрос работает."""
    response = client.post(
        "/api/optimizer/balance",
        params={
            "land_area_ga": 10.0,
            "density": 2.0,
            "population": 5000,
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert "base_scenario" in data
    assert "optimized_scenario" in data
    assert "improvement" in data

def test_optimizer_improves_f_social():
    """Оптимизация улучшает F_соц."""
    response = client.post(
        "/api/optimizer/balance",
        params={
            "land_area_ga": 12.5,
            "density": 2.5,
            "population": 6250,
        }
    )

    data = response.json()

    assert data["optimized_scenario"]["f_social"] > data["base_scenario"]["f_social"]
    assert data["improvement"]["percent"] > 0
```

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint4_optimizer_ui.md`

**В отчёте должны быть:**

1. ✅ API endpoint `/api/optimizer/balance` создан
2. ✅ React компонент `OptimizerDemo` создан
3. ✅ Форма ввода параметров работает
4. ✅ Таблица сравнения сценариев отображается
5. ✅ График улучшения F_соц
6. ✅ График сходимости (история итераций)
7. ✅ Показ рангов и коэффициентов
8. ✅ Тесты API (2+ шт.)
9. ✅ Скриншот UI
10. ✅ Нет linting-ошибок

---

## Constraints

- **Max files:** 3 файла (routes_optimizer.py, OptimizerDemo.tsx, test_api_optimizer.py)
- **Дизайн:** Использовать Datta Able template
- **Графики:** Использовать recharts или аналог
- **Type hints:** Обязательны (backend)
- **TypeScript:** Обязателен (frontend)
- **PEP 8:** Обязателен

---

## Acceptance Criteria

- [ ] API endpoint `/api/optimizer/balance` создан
- [ ] Endpoint возвращает базовый и оптимизированный сценарии
- [ ] React компонент `OptimizerDemo` создан
- [ ] Форма ввода работает (4 параметра)
- [ ] Таблица сравнения отображается корректно
- [ ] Показано улучшение F_соц (абсолютное и %)
- [ ] График сходимости (F_соц по итерациям)
- [ ] Показаны ранги и коэффициенты
- [ ] 2+ теста API pass
- [ ] Нет linting-ошибок
- [ ] Компонент добавлен в роутинг
- [ ] Скриншот в отчете
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-20 (4-6 часов работы)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 3.1 — BalanceOptimizer (DONE)

**Блокирует задачи:**
- Task 4.2 — Экспорт результатов
- Task 4.3 — Расширенная визуализация

---

## Примечания

### UI компоненты

**Нужны:**
- Input (текстовые поля для параметров)
- Button (кнопка "Оптимизировать")
- Table (таблица сравнения)
- Card (карточки для секций)
- Progress (индикатор улучшения)
- LineChart (график сходимости)

**Библиотеки:**
- Ant Design (если используется)
- Recharts (для графиков)
- Tailwind CSS (стили)

---

### Пример вывода

```
Параметры участка:
  Площадь: 12.5 га
  Плотность: 2.5
  Население: 6250

Результаты оптимизации:

┌──────────────────┬─────────────┬──────────────────┐
│ Показатель       │ Базовый     │ Оптимизированный │
├──────────────────┼─────────────┼──────────────────┤
│ F_соц            │ 0.426       │ 0.582 (+36.6%)   │
│ Образование      │ 1200 м²     │ 1400 м² (+17%)   │
│ Медицина         │ 800 м²      │ 950 м² (+19%)    │
│ Спорт            │ 1500 м²     │ 1700 м² (+13%)   │
└──────────────────┴─────────────┴──────────────────┘

Алгоритм:
  Итераций: 23
  Сходимость: достигнута

Ранги критериев:
  education: 1 (K=1.0)
  medical: 2 (K=0.5)
  sport: 5 (K=0.2)
```

---

**Приоритет:** 🟢 P2 (для демонстрации)

**Сложность:** Medium (4-6 часов)

**Важность:** Высокая для защиты диссертации (визуальная демонстрация)

