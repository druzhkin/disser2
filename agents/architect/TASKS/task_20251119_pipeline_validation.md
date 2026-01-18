# Task: Валидация полного пайплайна проекта (E2E проверка)

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** ВЫСОКИЙ (критично для защиты)
**Время:** 2-3 часа

---

## Цель

Проверить весь пайплайн от входных данных до выходных результатов:
- Что принимаем на вход
- Что происходит внутри
- Что отдаем на выход
- Соответствует ли это диссертации
- Корректны ли данные
- Реалистичны ли результаты

---

## Scope проверки

### 1. Входные данные
- Форматы
- Диапазоны
- Валидация
- Значения по умолчанию
- Реалистичность

### 2. Обработка (Business Logic)
- TepCalculator — корректность расчетов
- SocialEffectCalculator — правильность F_соц
- BalanceOptimizer — работа алгоритма
- Формулы соответствуют диссертации

### 3. Выходные данные
- Форматы
- Полнота
- Корректность значений
- Соответствие ожиданиям

### 4. Интеграция (E2E)
- Frontend → API → Backend → Response
- Экспорт (Excel, PDF)
- Все данные проходят корректно

---

## Задачи проверки

### Проверка 1: TepCalculator (ТЭП расчеты)

**Входные данные:**
```python
TepInput(
    land_area_ga=12.5,      # Площадь участка (га)
    density=2.5,            # Плотность [1.0-5.0]
    population=6250,        # Население
    non_residential_ratio=0.15  # Доля нежилой [0-0.5]
)
```

**Что проверить:**

1. **Валидация входных данных:**
   - [ ] `land_area_ga > 0` — нельзя отрицательную площадь
   - [ ] `1.0 <= density <= 5.0` — диапазон плотности
   - [ ] `population > 0` — нельзя 0 жителей
   - [ ] `0 <= non_residential_ratio <= 0.5` — доля нежилой

2. **Корректность расчетов (по нормативам табл. 2.9):**
   - [ ] Жилая площадь = `land_area_ga × density × 10000` м²
   - [ ] Коммерческая = `residential × non_residential_ratio`
   - [ ] Рабочие места = `commercial / norm['jobs_per_m2']`
   - [ ] МСП розница = `commercial × norm['msp_ratio'] / norm['msp_area']`
   - [ ] Школы = `population / norm['school_places_per_1000'] × 1000`
   - [ ] Детсады = `population / norm['kindergarten_places_per_1000'] × 1000`
   - [ ] Медицина = `population × norm['medical_area_per_capita']`
   - [ ] Спорт = `population × norm['sport_area_per_capita']`

3. **Реалистичность результатов:**
   - [ ] Площади положительные
   - [ ] Значения в разумных пределах (не 10 млн м² на 12.5 га)
   - [ ] Соотношения логичные (жилая > коммерческая при ratio=0.15)

4. **Выходные данные (TepResult):**
   - [ ] Все поля заполнены
   - [ ] Типы корректные (float для площадей, int для мест)
   - [ ] Можно сериализовать в JSON

**Тест:**
```python
tep = TepCalculator()
result = tep.calculate(TepInput(
    land_area_ga=12.5,
    density=2.5,
    population=6250,
    non_residential_ratio=0.15
))

# Проверка
assert result.areas.residential > 0
assert result.areas.commercial > 0
assert result.jobs.total > 0
assert result.social_infra.school_places > 0
# ... остальные проверки

# Реалистичность
assert 20000 < result.areas.residential < 40000  # Примерно для 12.5 га × 2.5
assert result.jobs.total < result.areas.commercial / 10  # Реалистичная плотность
```

---

### Проверка 2: SocialEffectCalculator (F_соц)

**Входные данные:**
```python
TepResult + AHPResult (или default weights)
```

**Что проверить:**

1. **Нормализация [0, 1]:**
   - [ ] Все показатели нормализуются в [0, 1]
   - [ ] Формула: `(value - min) / (max - min)`
   - [ ] Clamping работает (не выходит за [0, 1])

2. **Веса (динамические из AHP или default):**
   - [ ] Сумма весов = 1.0
   - [ ] Все веса > 0
   - [ ] 5 весов: education, medical, sport, retail_msp, jobs

3. **Расчет F_соц (формула 2.19):**
   - [ ] `F_соц = Σ(w_i × n_i)`
   - [ ] Результат в [0, 1]
   - [ ] Если все показатели max → F_соц близко к 1
   - [ ] Если все показатели min → F_соц близко к 0

4. **Выходные данные (SocialEffectResult):**
   - [ ] `F_social` in [0, 1]
   - [ ] `components` содержит все 5 показателей (normalized)
   - [ ] `weights` содержит все 5 весов
   - [ ] `raw_values` содержит исходные значения

**Тест:**
```python
social = SocialEffectCalculator()
result = social.calculate(tep_result)

# Проверка
assert 0 <= result.F_social <= 1
assert abs(sum(result.weights.values()) - 1.0) < 0.001
assert all(0 <= v <= 1 for v in result.components.__dict__.values())

# Формула 2.19
manual_f_soc = (
    result.weights['education'] * result.components.education_norm +
    result.weights['medical'] * result.components.medical_norm +
    result.weights['sport'] * result.components.sport_norm +
    result.weights['retail_msp'] * result.components.retail_msp_norm +
    result.weights['jobs'] * result.components.jobs_norm
)
assert abs(manual_f_soc - result.F_social) < 0.0001
```

---

### Проверка 3: BalanceOptimizer (Оптимизация)

**Входные данные:**
```python
land_area_ga=12.5
density=2.5
population=6250
non_residential_ratio=0.15
```

**Что проверить:**

1. **Базовый сценарий:**
   - [ ] Создается через `TepCalculator`
   - [ ] Расчитывается `F_соц` базовый
   - [ ] Все площади положительные

2. **Ранжирование (подготовка к оптимизации):**
   - [ ] Показатели ранжируются по нормализованным значениям
   - [ ] Ранг 1 = максимальный показатель
   - [ ] Ранги от 1 до 5 (5 показателей)

3. **Коэффициенты приоритета (формула 2.21):**
   - [ ] `K_i = 1 / R_i`
   - [ ] Ранг 1 → K = 1.0
   - [ ] Ранг 2 → K = 0.5
   - [ ] Ранг 3 → K = 0.333
   - [ ] Ранг 4 → K = 0.25
   - [ ] Ранг 5 → K = 0.2

4. **Итерационный алгоритм (формула 2.20):**
   - [ ] `S_i^(k+1) = S_i^(k) + ΔS × K_i`
   - [ ] Площади увеличиваются пропорционально K_i
   - [ ] Показатели с высоким K растут быстрее

5. **Ограничения (формула 2.22):**
   - [ ] `Σ S_i ≤ S_участка × α`
   - [ ] Общая площадь не превышает лимит
   - [ ] α = 0.7 (default)

6. **Сходимость (формула 2.23):**
   - [ ] `|F_соц^(k+1) - F_соц^(k)| < ε`
   - [ ] Останавливается при малом изменении
   - [ ] ε = 0.001 (default)

7. **Оптимизированный сценарий:**
   - [ ] F_соц улучшается (больше базового)
   - [ ] Площади увеличены
   - [ ] Все ограничения соблюдены

8. **Выходные данные (BalanceOptimizerResult):**
   - [ ] `base_scenario` корректный
   - [ ] `optimized_scenario` корректный
   - [ ] `improvement` положительное (%)
   - [ ] `iterations` массив с историей
   - [ ] `convergence_achieved` = true/false
   - [ ] `ranks` корректные
   - [ ] `priority_coefficients` корректные

**Тест:**
```python
optimizer = BalanceOptimizer(
    land_area_ga=12.5,
    density=2.5,
    population=6250
)
result = optimizer.optimize()

# Проверка улучшения
assert result.optimized_scenario.f_social > result.base_scenario.f_social

# Проверка формулы 2.21
for key, rank in result.ranks.items():
    expected_k = 1.0 / rank
    actual_k = result.priority_coefficients[key]
    assert abs(expected_k - actual_k) < 0.001

# Проверка ограничений (2.22)
land_area_m2 = 12.5 * 10000
alpha = 0.7
assert result.optimized_scenario.total_area_used <= land_area_m2 * alpha

# Проверка итераций
assert len(result.iterations) > 0
assert result.iterations[0].f_social == result.base_scenario.f_social
assert result.iterations[-1].f_social == result.optimized_scenario.f_social
```

---

### Проверка 4: API Integration (E2E)

**Endpoint 1: `/api/finance/calc-with-social`**

**Запрос:**
```
POST /api/finance/calc-with-social?land_area_ga=12.5&density=2.5&population=6250&non_residential_ratio=0.15
```

**Что проверить:**
- [ ] API принимает параметры
- [ ] Вызывается `TepCalculator`
- [ ] Вызывается `SocialEffectCalculator`
- [ ] Возвращается JSON с `tep`, `social`, `f_social`
- [ ] Все поля заполнены
- [ ] Типы корректные

**Ожидаемый ответ:**
```json
{
  "tep": {
    "areas": {...},
    "jobs": {...},
    "social_infra": {...}
  },
  "social": {
    "F_social": 0.426,
    "components": {...},
    "weights": {...},
    "raw_values": {...}
  },
  "f_social": 0.426
}
```

---

**Endpoint 2: `/api/optimizer/balance`**

**Запрос:**
```
POST /api/optimizer/balance
{
  "land_area_ga": 12.5,
  "density": 2.5,
  "population": 6250,
  "non_residential_ratio": 0.15
}
```

**Что проверить:**
- [ ] API принимает JSON body
- [ ] Вызывается `BalanceOptimizer`
- [ ] Возвращается полный результат оптимизации
- [ ] `base_scenario` заполнен
- [ ] `optimized_scenario` заполнен
- [ ] `improvement` рассчитано
- [ ] `iterations` содержит историю
- [ ] `algorithm` содержит ранги и коэффициенты

**Ожидаемый ответ:**
```json
{
  "base_scenario": {
    "name": "Базовый",
    "f_social": 0.426,
    "areas": {...},
    "total_area_used": 9000,
    "land_use_percent": 7.2
  },
  "optimized_scenario": {
    "name": "Оптимизированный",
    "f_social": 0.582,
    "areas": {...},
    "total_area_used": 10800,
    "land_use_percent": 8.64
  },
  "improvement": {
    "absolute": 0.156,
    "percent": 36.6
  },
  "algorithm": {
    "total_iterations": 23,
    "convergence_achieved": true,
    "ranks": {...},
    "priority_coefficients": {...}
  },
  "iterations": [...]
}
```

---

**Endpoint 3: `/api/export/excel`**

**Запрос:**
```
GET /api/export/excel?land_area_ga=12.5&density=2.5&population=6250
```

**Что проверить:**
- [ ] API принимает параметры
- [ ] Вызывается оптимизация
- [ ] Создается Excel файл
- [ ] Файл скачивается
- [ ] Файл можно открыть в Excel
- [ ] 4 листа: Параметры, Сравнение, Итерации, Алгоритм
- [ ] Данные корректные

**Проверка содержимого Excel:**
- [ ] Лист "Параметры": входные данные
- [ ] Лист "Сравнение": базовый vs оптимизированный
- [ ] Лист "Итерации": F_соц по итерациям
- [ ] Лист "Алгоритм": ранги, коэффициенты

---

**Endpoint 4: `/api/export/pdf`**

**Запрос:**
```
GET /api/export/pdf?land_area_ga=12.5&density=2.5&population=6250
```

**Что проверить:**
- [ ] API принимает параметры
- [ ] Создается PDF файл
- [ ] Файл скачивается
- [ ] Файл можно открыть в PDF reader
- [ ] Содержит таблицы
- [ ] Содержит информацию об алгоритме
- [ ] Данные корректные

---

### Проверка 5: Frontend UI (E2E)

**Страница:** `/balance-optimization`

**Сценарий 1: Полный цикл оптимизации**

1. **Открыть страницу:**
   - [ ] Страница загружается
   - [ ] Форма ввода видна
   - [ ] Поля заполнены значениями по умолчанию

2. **Ввести параметры:**
   ```
   Площадь участка: 12.5
   Плотность: 2.5
   Население: 6250
   Доля нежилой: 0.15
   ```
   - [ ] Можно ввести значения
   - [ ] Валидация работает (min, max, step)

3. **Нажать "Запустить оптимизацию":**
   - [ ] Кнопка меняется на "Оптимизация..."
   - [ ] Кнопка становится disabled
   - [ ] Отправляется запрос к API

4. **Ожидание ответа:**
   - [ ] Показывается loading состояние
   - [ ] Результаты не показываются пока идет загрузка

5. **Отображение результатов:**
   - [ ] Таблица сравнения появляется
   - [ ] Показывается базовый vs оптимизированный
   - [ ] F_социальный улучшился
   - [ ] Все 6 показателей отображаются
   - [ ] Улучшения рассчитаны в %
   - [ ] График сходимости появляется
   - [ ] Информация об алгоритме появляется

6. **Проверка данных в UI:**
   - [ ] `F_social` базовый ≈ 0.426
   - [ ] `F_social` оптимизированный ≈ 0.582
   - [ ] Улучшение ≈ 36.6%
   - [ ] Образование увеличилось ≈ 16.7%
   - [ ] Медицина увеличилась ≈ 18.8%
   - [ ] Спорт увеличился ≈ 13.3%
   - [ ] Итерации: 20-25
   - [ ] Сходимость: достигнута

7. **Экспорт Excel:**
   - [ ] Нажать кнопку "Скачать Excel"
   - [ ] Файл скачивается
   - [ ] Имя файла: `optimization_result.xlsx`
   - [ ] Файл открывается в Excel
   - [ ] Данные корректные

8. **Экспорт PDF:**
   - [ ] Нажать кнопку "Скачать PDF"
   - [ ] Файл скачивается
   - [ ] Имя файла: `optimization_result.pdf`
   - [ ] Файл открывается в PDF reader
   - [ ] Данные корректные

---

### Проверка 6: Корректность данных по диссертации

**Что сверить:**

1. **Нормативы ТЭП (табл. 2.9):**
   - [ ] Школы: 100 мест на 1000 жителей
   - [ ] Детсады: 70 мест на 1000 жителей
   - [ ] Медицина: 0.3 м² на человека
   - [ ] Спорт: 0.5 м² на человека
   - [ ] Рабочие места: 50 м² на место
   - [ ] МСП: 15% от коммерческой

2. **Формула F_соц (2.19):**
   - [ ] `F_соц = Σ(w_i × n_i)`
   - [ ] 5 показателей
   - [ ] Нормализация [0, 1]
   - [ ] Веса в сумме = 1.0

3. **Формулы оптимизации (2.20-2.23):**
   - [ ] 2.20: Итерация `S_i^(k+1) = S_i^(k) + ΔS × K_i`
   - [ ] 2.21: Приоритет `K_i = 1 / R_i`
   - [ ] 2.22: Ограничение `Σ S_i ≤ S_участка × α`
   - [ ] 2.23: Сходимость `|F^(k+1) - F^(k)| < ε`

---

### Проверка 7: Граничные случаи (Edge Cases)

**Тест 1: Минимальные значения**
```python
land_area_ga=1.0
density=1.0
population=100
```
- [ ] Расчет не падает
- [ ] Результаты положительные
- [ ] F_соц в [0, 1]

**Тест 2: Максимальные значения**
```python
land_area_ga=100.0
density=5.0
population=100000
```
- [ ] Расчет не падает
- [ ] Результаты реалистичные
- [ ] Оптимизация работает

**Тест 3: Граница ограничений**
```python
land_area_ga=5.0
density=4.0
population=10000
land_use_coeff=0.9  # Высокая загрузка
```
- [ ] Ограничения соблюдаются
- [ ] Оптимизация не превышает лимит

**Тест 4: Нулевая доля нежилой**
```python
non_residential_ratio=0.0
```
- [ ] Коммерческая площадь = 0
- [ ] Рабочие места = 0
- [ ] МСП = 0
- [ ] Остальные показатели корректные

**Тест 5: Максимальная доля нежилой**
```python
non_residential_ratio=0.5
```
- [ ] Коммерческая = 50% от жилой
- [ ] Рабочие места увеличены
- [ ] МСП увеличены

---

### Проверка 8: Реалистичность результатов

**Базовый сценарий (12.5 га, density 2.5, 6250 жителей):**

**Ожидаемые значения:**
- Жилая площадь: ~31,250 м² (12.5 × 2.5 × 1000)
- Коммерческая: ~4,688 м² (31250 × 0.15)
- Рабочие места: ~90-100 шт (4688 / 50)
- МСП розница: ~10-15 шт
- Школы: ~625 мест (6250 / 1000 × 100)
- Детсады: ~438 мест (6250 / 1000 × 70)
- Медицина: ~1,875 м² (6250 × 0.3)
- Спорт: ~3,125 м² (6250 × 0.5)

**Проверить:**
- [ ] Значения в этих диапазонах (±20%)
- [ ] Соотношения логичные
- [ ] Нет аномалий (отрицательные, 0, миллионы)

**Оптимизированный сценарий:**
- [ ] Все площади ≥ базовых
- [ ] Улучшение F_соц 20-40%
- [ ] Итерации 15-30
- [ ] Ограничения соблюдены

---

## Критерии приемки

### Технические
- [ ] Все модули проходят unit тесты
- [ ] API endpoints работают
- [ ] Frontend отображает данные
- [ ] Экспорт генерирует файлы
- [ ] 0 ошибок в консоли
- [ ] 0 linting ошибок

### Корректность данных
- [ ] Входные данные валидируются
- [ ] Расчеты соответствуют формулам
- [ ] Выходные данные корректные
- [ ] Реалистичные значения
- [ ] Улучшение F_соц положительное

### Соответствие диссертации
- [ ] Нормативы ТЭП (табл. 2.9) применяются
- [ ] Формула 2.19 реализована
- [ ] Формулы 2.20-2.23 реализованы
- [ ] Ограничения соблюдаются
- [ ] Сходимость работает

### E2E
- [ ] Frontend → API → Backend → Response
- [ ] Все данные проходят корректно
- [ ] UI отображает результаты
- [ ] Экспорт работает

---

## Формат отчета

Создать файл: `agents/executor/REPORTS/report_20251119_pipeline_validation.md`

**Структура:**

```markdown
# Отчет: Валидация пайплайна проекта

## Проверка 1: TepCalculator
- Входные данные: ✅/❌
- Расчеты: ✅/❌
- Выходные данные: ✅/❌
- Тесты: [результаты]
- Реалистичность: ✅/❌

## Проверка 2: SocialEffectCalculator
- Нормализация: ✅/❌
- Веса: ✅/❌
- F_соц: ✅/❌
- Тесты: [результаты]

## Проверка 3: BalanceOptimizer
- Формула 2.20: ✅/❌
- Формула 2.21: ✅/❌
- Формула 2.22: ✅/❌
- Формула 2.23: ✅/❌
- Улучшение: ✅/❌
- Тесты: [результаты]

## Проверка 4: API Integration
- /finance/calc-with-social: ✅/❌
- /optimizer/balance: ✅/❌
- /export/excel: ✅/❌
- /export/pdf: ✅/❌

## Проверка 5: Frontend UI
- Форма ввода: ✅/❌
- Таблица результатов: ✅/❌
- График: ✅/❌
- Экспорт: ✅/❌

## Проверка 6: Соответствие диссертации
- Нормативы ТЭП: ✅/❌
- Формула 2.19: ✅/❌
- Формулы 2.20-2.23: ✅/❌

## Проверка 7: Граничные случаи
- Минимальные значения: ✅/❌
- Максимальные значения: ✅/❌
- Edge cases: ✅/❌

## Проверка 8: Реалистичность
- Базовый сценарий: ✅/❌
- Оптимизированный: ✅/❌
- Данные логичные: ✅/❌

## ИТОГО
- Все проверки пройдены: ✅/❌
- Критичные проблемы: [список]
- Рекомендации: [список]
```

---

## Инструменты для проверки

### Запуск тестов
```bash
cd disser/backend
pytest tests/ -v --tb=short
```

### Запуск backend
```bash
uvicorn main:app --reload
```

### Запуск frontend
```bash
cd disser/frontend
npm run dev
```

### Curl тесты
```bash
# ТЭП + F_соц
curl -X POST "http://localhost:8000/api/finance/calc-with-social?land_area_ga=12.5&density=2.5&population=6250"

# Оптимизация
curl -X POST "http://localhost:8000/api/optimizer/balance" \
  -H "Content-Type: application/json" \
  -d '{"land_area_ga": 12.5, "density": 2.5, "population": 6250}'

# Excel
curl -X GET "http://localhost:8000/api/export/excel?land_area_ga=12.5&density=2.5&population=6250" \
  -o test_result.xlsx

# PDF
curl -X GET "http://localhost:8000/api/export/pdf?land_area_ga=12.5&density=2.5&population=6250" \
  -o test_result.pdf
```

### Python проверка
```python
# Ручная проверка расчетов
from backend.modules.tep.calculator import TepCalculator, TepInput
from backend.modules.social.effects import SocialEffectCalculator
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer

# TEP
tep = TepCalculator()
tep_result = tep.calculate(TepInput(
    land_area_ga=12.5,
    density=2.5,
    population=6250
))
print(f"Residential: {tep_result.areas.residential}")
print(f"Jobs: {tep_result.jobs.total}")

# F_соц
social = SocialEffectCalculator()
social_result = social.calculate(tep_result)
print(f"F_social: {social_result.F_social}")

# Оптимизация
optimizer = BalanceOptimizer(
    land_area_ga=12.5,
    density=2.5,
    population=6250
)
opt_result = optimizer.optimize()
print(f"Base F_social: {opt_result.base_scenario.f_social}")
print(f"Optimized F_social: {opt_result.optimized_scenario.f_social}")
print(f"Improvement: {opt_result.f_social_improvement_percent}%")
```

---

## Время выполнения

| Проверка | Время |
|----------|-------|
| TepCalculator | 20 мин |
| SocialEffectCalculator | 20 мин |
| BalanceOptimizer | 30 мин |
| API Integration | 20 мин |
| Frontend UI | 20 мин |
| Соответствие диссертации | 15 мин |
| Граничные случаи | 15 мин |
| Реалистичность | 10 мин |
| Отчет | 20 мин |
| **ИТОГО** | **2.5 часа** |

---

## Приоритет

**ВЫСОКИЙ** — критично для уверенности в защите

**Цель:** Убедиться, что весь пайплайн работает корректно от начала до конца

---

**Архитектор:** AI Architect
**Дата:** 2025-11-19
**Статус:** READY TO EXECUTE

