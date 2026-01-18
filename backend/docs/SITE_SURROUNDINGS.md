# Оценка окружения участка КРТ — Документация

## Обзор

Модуль для оценки социального окружения участка комплексного развития территорий (КРТ).

**Файлы:**
- Модель: `backend/models/site_surroundings.py`
- API: `backend/api/routes_site.py`
- UI: `disser/frontend/src/components/SiteSurroundingsEditor.tsx`

**Версия:** 1.0
**Дата создания:** 2025-11-19

---

## Структура данных

### Иерархия

```
SiteSurroundings
├─ Окружение (weight: 0.1)
│  └─ Позитивное (weight: 0.25)
│     ├─ Зона 1: До 5 минут пешей доступности (weight: 0.6, score: 1.6)
│     │  ├─ Образование (0.5) ✓/✗
│     │  ├─ Медицина (0.3) ✓/✗
│     │  ├─ Спорт (0.1) ✓/✗
│     │  ├─ Торговля (0.0) ✓/✗
│     │  └─ Рабочие места (0.1) ✓/✗
│     ├─ Зона 2: До 10 минут пешей доступности (weight: 0.3, score: 3.8)
│     │  └─ ... те же категории
│     └─ Зона 3: Более 15 минут пешей доступности (weight: 0.1, score: 9.4)
│        └─ ... те же категории
```

### Значения по умолчанию

| Зона | Вес | Балл | Образование | Медицина | Спорт | Торговля | Рабочие места |
|------|-----|------|-------------|----------|-------|----------|---------------|
| До 5 мин | 0.6 | 1.6 | 0.5 (✗) | 0.3 (✗) | 0.1 (✗) | 0.0 (✗) | 0.1 (✗) |
| До 10 мин | 0.3 | 3.8 | 0.5 (✗) | 0.3 (✗) | 0.1 (✗) | 0.0 (✗) | 0.1 (✗) |
| Более 15 мин | 0.1 | 9.4 | 0.5 (✓) | 0.3 (✓) | 0.1 (✓) | 0.0 (✓) | 0.1 (✓) |

**Примечание:** По умолчанию все объекты есть только в зоне 15+ минут (самая дальняя).

---

## Модели данных

### SiteSurroundings

Главный класс для оценки окружения.

```python
from backend.models.site_surroundings import SiteSurroundings, DEFAULT_SITE_SURROUNDINGS

# Использовать дефолтные значения
surroundings = DEFAULT_SITE_SURROUNDINGS

# Рассчитать балл
total_score = surroundings.calculate_total_score()
print(f"Общий балл: {total_score}")

# Получить структуру
data = surroundings.to_dict()
print(data)
```

### DistanceZone

Зона удаленности объектов.

```python
zone = surroundings.zone_5min

# Название зоны
print(zone.name)  # "До 5 минут пешей доступности"

# Вес зоны
print(zone.weight)  # 0.6

# Балл зоны
print(zone.score)  # 1.6

# Веса категорий
print(zone.categories.education)  # 0.5
print(zone.categories.medical)    # 0.3

# Наличие объектов
print(zone.availability.education)  # False (по умолчанию)
print(zone.availability.medical)    # False

# Рассчитать взвешенный балл зоны
weighted_score = zone.calculate_weighted_score()
print(f"Взвешенный балл: {weighted_score}")
```

### SurroundingAvailability

Отметки о наличии объектов.

```python
from backend.models.site_surroundings import SurroundingAvailability

availability = SurroundingAvailability(
    education=True,   # Есть школы/детсады
    medical=False,    # Нет медицины
    sport=True,       # Есть спортобъекты
    retail=False,     # Нет торговли
    jobs=True         # Есть рабочие места
)
```

---

## API Endpoints

### GET /api/site/surroundings/default

Получить дефолтные значения оценки окружения.

**Response:**
```json
{
  "surrounding_weight": 0.1,
  "positive_weight": 0.25,
  "zones": {
    "5min": {
      "name": "До 5 минут пешей доступности",
      "weight": 0.6,
      "score": 1.6,
      "categories": {
        "education": 0.5,
        "medical": 0.3,
        "sport": 0.1,
        "retail": 0.0,
        "jobs": 0.1
      },
      "availability": {
        "education": false,
        "medical": false,
        "sport": false,
        "retail": false,
        "jobs": false
      },
      "weighted_score": 0.0
    },
    "10min": {...},
    "15min": {
      "availability": {
        "education": true,
        "medical": true,
        "sport": true,
        "retail": true,
        "jobs": true
      },
      "weighted_score": 0.01
    }
  },
  "total_score": 0.0025,
  "availability_summary": {...}
}
```

### POST /api/site/surroundings/calculate

Рассчитать балл с учетом пользовательских отметок.

**Request:**
```json
{
  "zones": {
    "5min": {
      "name": "До 5 минут пешей доступности",
      "weight": 0.6,
      "score": 1.6,
      "categories": {"education": 0.5, "medical": 0.3, "sport": 0.1, "retail": 0.0, "jobs": 0.1},
      "availability": {"education": true, "medical": false, "sport": false, "retail": false, "jobs": false}
    },
    ...
  }
}
```

**Response:**
```json
{
  "total_score": 0.0075,
  ...
}
```

### PATCH /api/site/surroundings/availability

Обновить отметку о наличии объекта.

**Request:**
```
PATCH /api/site/surroundings/availability?zone=5min&category=education&available=true
```

**Response:**
```json
{
  "total_score": 0.0075,
  ...
}
```

### GET /api/site/surroundings/availability-summary

Получить сводку о наличии объектов.

**Response:**
```json
{
  "5min": {
    "education": false,
    "medical": false,
    "sport": false,
    "retail": false,
    "jobs": false
  },
  "10min": {...},
  "15min": {
    "education": true,
    "medical": true,
    "sport": true,
    "retail": true,
    "jobs": true
  }
}
```

---

## Использование на фронтенде

### React компонент

```tsx
import SiteSurroundingsEditor from '@/components/SiteSurroundingsEditor';

function ProjectPage() {
  return (
    <div>
      <h1>Параметры участка</h1>
      <SiteSurroundingsEditor />
    </div>
  );
}
```

### Функциональность

1. **Автозагрузка дефолтных значений** при монтировании компонента
2. **Чекбоксы** для отметки наличия объектов по категориям и зонам
3. **Автоматический пересчет** общего балла при изменении
4. **Кнопка сброса** к значениям по умолчанию
5. **Таблица** с визуализацией весов и баллов

---

## Интеграция с оптимизацией

### Использование в BalanceOptimizer (Task 3.1)

```python
from backend.models.site_surroundings import SiteSurroundings
from backend.modules.optimizer.balance_optimizer import BalanceOptimizer

# 1. Получить оценку окружения от пользователя
surroundings = SiteSurroundings(...)  # из API

# 2. Рассчитать балл окружения
site_score = surroundings.calculate_total_score()

# 3. Использовать в оптимизации как дополнительный параметр
optimizer = BalanceOptimizer(
    site_area_ga=12.5,
    density=2.5,
    population=6250,
    surroundings=surroundings  # ← передать оценку окружения
)

# 4. Оптимизировать с учетом окружения
result = optimizer.optimize()

# Результат учитывает:
# - Существующие объекты в окружении (из surroundings)
# - Недостающие объекты (нужно построить больше)
# - Приоритетность категорий (из весов surroundings)
```

### Mapping: Окружение → F_соц

```python
# Оценка окружения влияет на F_соц через коррекцию весов

# Если в зоне 5 мин есть школы → меньше нужно строить
if surroundings.zone_5min.availability.education:
    # Снизить вес образования в F_соц
    education_weight *= 0.5

# Если в зоне 10 мин нет медицины → больше нужно строить
if not surroundings.zone_10min.availability.medical:
    # Увеличить вес медицины в F_соц
    medical_weight *= 1.5
```

---

## Формула расчета балла

### Общий балл окружения

```
Total Score = (Score_5min + Score_10min + Score_15min) × Positive_Weight × Surrounding_Weight
```

где:
- `Score_Xmin` — взвешенный балл зоны X минут
- `Positive_Weight = 0.25` — вес позитивного окружения
- `Surrounding_Weight = 0.1` — вес категории "Окружение"

### Взвешенный балл зоны

```
Score_Zone = (Σ Category_Weight × Availability) × Zone_Weight
```

где:
- `Category_Weight` — вес категории (education, medical, sport, retail, jobs)
- `Availability` — наличие объекта (1 если есть, 0 если нет)
- `Zone_Weight` — вес зоны (0.6 для 5 мин, 0.3 для 10 мин, 0.1 для 15 мин)

### Пример расчета

**Исходные данные:**
- Зона 5 мин: образование ✓ (0.5), медицина ✗ (0.3)
- Зона 10 мин: всё ✗
- Зона 15 мин: всё ✓ (0.5 + 0.3 + 0.1 + 0.0 + 0.1 = 1.0)

**Расчет:**
```python
Score_5min = (0.5 × 1 + 0.3 × 0 + ...) × 0.6 = 0.5 × 0.6 = 0.3
Score_10min = 0 × 0.3 = 0.0
Score_15min = 1.0 × 0.1 = 0.1

Total = (0.3 + 0.0 + 0.1) × 0.25 × 0.1 = 0.4 × 0.025 = 0.01
```

---

## Примеры использования

### Пример 1: Участок в центре города (всё близко)

```python
surroundings = SiteSurroundings()

# Всё есть в 5 минутах
surroundings.zone_5min.availability = SurroundingAvailability(
    education=True, medical=True, sport=True, retail=True, jobs=True
)

score = surroundings.calculate_total_score()
# score ≈ 0.015 (высокий балл)
```

### Пример 2: Участок на окраине (всё далеко)

```python
surroundings = SiteSurroundings()

# Всё есть только в 15+ минутах (по умолчанию)
score = surroundings.calculate_total_score()
# score ≈ 0.0025 (низкий балл)
```

### Пример 3: Смешанное окружение

```python
surroundings = SiteSurroundings()

# В 5 мин: только школы
surroundings.zone_5min.availability.education = True

# В 10 мин: медицина и торговля
surroundings.zone_10min.availability.medical = True
surroundings.zone_10min.availability.retail = True

# В 15 мин: остальное (по умолчанию)
score = surroundings.calculate_total_score()
# score ≈ 0.0085
```

---

## Тестирование

### Unit тесты

```python
import pytest
from backend.models.site_surroundings import SiteSurroundings, SurroundingAvailability

def test_default_surroundings():
    """Дефолтные значения корректны."""
    s = SiteSurroundings()

    assert s.zone_5min.weight == 0.6
    assert s.zone_10min.weight == 0.3
    assert s.zone_15min.weight == 0.1

    # В 15 мин всё есть по умолчанию
    assert s.zone_15min.availability.education == True

def test_calculate_weighted_score():
    """Взвешенный балл рассчитывается верно."""
    s = SiteSurroundings()

    # Включить всё в зоне 5 мин
    s.zone_5min.availability = SurroundingAvailability(
        education=True, medical=True, sport=True, retail=True, jobs=True
    )

    # (0.5 + 0.3 + 0.1 + 0.0 + 0.1) × 0.6 = 0.6
    weighted = s.zone_5min.calculate_weighted_score()
    assert weighted == pytest.approx(0.6)

def test_total_score():
    """Общий балл рассчитывается верно."""
    s = SiteSurroundings()

    # По умолчанию (только 15 мин)
    score = s.calculate_total_score()
    # (0 + 0 + 0.1) × 0.25 × 0.1 = 0.0025
    assert score == pytest.approx(0.0025)
```

---

## TODO

- [ ] Создать тесты: `backend/tests/test_site_surroundings.py`
- [ ] Интегрировать с `BalanceOptimizer` (Task 3.1)
- [ ] Добавить визуализацию на карте (какие объекты где)
- [ ] Поддержка кастомных категорий (пользователь добавляет свои)
- [ ] Экспорт в PDF/Excel

---

## Контакты

**Файлы:**
- Модель: `backend/models/site_surroundings.py`
- API: `backend/api/routes_site.py`
- UI: `disser/frontend/src/components/SiteSurroundingsEditor.tsx`
- Документация: `backend/docs/SITE_SURROUNDINGS.md`

**Автор:** AI Architect
**Дата:** 2025-11-19

