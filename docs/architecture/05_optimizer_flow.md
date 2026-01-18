# Алгоритм оптимизации баланса

## Поток оптимизации

```mermaid
flowchart TD
    Start([Начало]) --> Init[Инициализация параметров]
    Init --> Baseline[Расчет базового сценария]

    Baseline --> TEP1[TepCalculator]
    TEP1 --> FSoc1[Расчет F_соц]
    Baseline --> FM1[FinancialModel]
    FM1 --> NPV1[Расчет NPV]

    FSoc1 --> Score1["F_base = α×NPV + β×F_соц"]
    NPV1 --> Score1

    Score1 --> Optimize[Итеративная оптимизация]

    Optimize --> Adjust[Изменение параметров]
    Adjust --> CheckConstraints{Все ограничения<br/>соблюдены?}

    CheckConstraints -->|Нарушены| Adjust
    CheckConstraints -->|OK| TEP2[Пересчет ТЭП]

    TEP2 --> FSoc2[Пересчет F_соц]
    TEP2 --> FM2[Пересчет финмодели]
    FM2 --> NPV2[Пересчет NPV]

    FSoc2 --> Score2["F_new = α×NPV + β×F_соц"]
    NPV2 --> Score2

    Score2 --> Compare{F_new > F_best?}
    Compare -->|Да| UpdateBest[Обновить F_best]
    Compare -->|Нет| CheckIter

    UpdateBest --> CheckIter{Итераций < Max?}
    CheckIter -->|Да| Adjust
    CheckIter -->|Нет| Result[Собрать результаты]

    Result --> End([Оптимизированный сценарий])

    style Optimize fill:#ffe6cc
    style Score1 fill:#ccffcc
    style Score2 fill:#ccffcc
    style UpdateBest fill:#ccffff
```

## Параметры оптимизации

### Входные параметры

| Параметр | Тип | Диапазон | Значение по умолчанию |
|----------|-----|----------|----------------------|
| area_ha | float | 0.5 - 10 | 2.28 |
| population | int | 1000 - 100000 | 5000 |
| density | float | 1.0 - 5.0 | 2.5 |
| residential_share | float | 0.6 - 0.95 | 0.80 |
| commercial_share | float | 0.05 - 0.30 | 0.15 |
| use_financial_model | bool | true/false | true |

### Ограничения

```python
# Плотность застройки
1.0 <= density <= 5.0

# Распределение площадей
residential + commercial + parking + green <= 1.0
residential >= 0.60
commercial >= 0.05

# ТЭП соответствие нормативам
housing_area >= population * 18
places_kindergarten >= population * 60 / 1000
places_school >= population * 117 / 1000
```

## Алгоритм BalanceOptimizer

### Класс BalanceOptimizer

```python
class BalanceOptimizer:
    def __init__(self, params: OptimizationParams):
        self.params = params
        self.best_score = -inf
        self.best_solution = None
        self.iterations = 0

    def optimize(self) -> OptimizationResult:
        # 1. Расчет базового сценария
        baseline = self._calculate_baseline()
        self.best_solution = baseline
        self.best_score = baseline.score

        # 2. Итеративная оптимизация
        while self.iterations < MAX_ITERATIONS:
            # 2.1 Генерация нового решения
            candidate = self._generate_candidate()

            # 2.2 Проверка ограничений
            if not self._check_constraints(candidate):
                continue

            # 2.3 Расчет целевой функции
            candidate_score = self._calculate_score(candidate)

            # 2.4 Обновление лучшего решения
            if candidate_score > self.best_score:
                self.best_score = candidate_score
                self.best_solution = candidate

            self.iterations += 1

        return OptimizationResult(
            baseline=baseline,
            optimized=self.best_solution,
            improvement=self.best_score - baseline.score
        )
```

## Целевая функция

### Формула 2.20-2.23

```
F = α × f_financial + β × f_social

где:
  α - коэффициент финансового приоритета
  β - коэффициент социального приоритета
  α + β = 1
```

### Нормализация

```
f_financial = (NPV - NPV_min) / (NPV_max - NPV_min)
f_social = F_соц  # уже нормализована на 0..1
```

### Типичные сценарии

| Сценарий | α | β | Описание |
|----------|---|---|----------|
| Финансово ориентированный | 0.8 | 0.2 | Максимум прибыли |
| Сбалансированный | 0.6 | 0.4 | Финансы + социум |
| Социально ориентированный | 0.4 | 0.6 | Максимум социума |
| Полностью социальный | 0.2 | 0.8 | Социальное развитие |

## Результаты оптимизации

### Структура результата

```json
{
  "baseline": {
    "density": 2.5,
    "residential_share": 0.80,
    "commercial_share": 0.15,
    "f_social": 0.87,
    "npv": 2.74e9,
    "score": 0.65
  },
  "optimized": {
    "density": 2.8,
    "residential_share": 0.78,
    "commercial_share": 0.18,
    "f_social": 0.92,
    "npv": 2.89e9,
    "score": 0.72
  },
  "improvement": {
    "density_delta": 0.3,
    "f_social_delta": 0.05,
    "npv_delta": 150e6,
    "score_improvement": 0.07
  },
  "recommendations": [
    "Увеличить плотность до 2.8",
    "Увеличить долю нежилого до 18%",
    "Добавить парковки"
  ]
}
```

## Интеграция с финансовой моделью

Когда `use_financial_model=true`:

1. Базовый сценарий использует финмодель
2. При каждой итерации пересчитываются KPI
3. NPV берется из реконструированной модели
4. Валидация проводится с точностью < 1%

## Производительность

| Метрика | Значение |
|---------|----------|
| Среднее время оптимизации | 2-5 сек |
| Максимум итераций | 1000 |
| Сходимость | 100+ итераций |
| Улучшение целевой функции | 5-15% |

