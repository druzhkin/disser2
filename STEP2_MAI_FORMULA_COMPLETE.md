# ШАГ 2 ЗАВЕРШЕН: Формула МАИ применена

**Дата:** 26 января 2026
**Статус:** ✅ COMPLETED

---

## Что сделано

### 1. Изменен `AHPWeightsCalculator`

**Файл:** `backend/modules/social/ahp_weights.py`

#### Удалено:
```python
# ❌ Жестко закодированные константы
DISTANCE_WEIGHTS = {
    "education": 5,
    "medical": 10,
    "sport": 15,
    ...
}
```

#### Добавлено:
```python
# ✅ Скорость ходьбы (стандарт)
WALKING_SPEED_M_PER_MIN = 80

# ✅ Новый метод calculate_weights()
def calculate_weights(
    self,
    plot_infrastructure: Dict[str, int],  # Расстояния в метрах
    use_library: bool = True              # Использовать библиотеку
) -> Dict[str, float]:
    """
    Формула: w_i = distance^(-1) × object_weight
    """
```

### 2. Применена формула из диссертации

**Формула (стр. 3, формула 2.19):**

```
w_i = distance^(-1) × object_weight
```

где:
- `distance` - удаленность в минутах (метры / 80)
- `object_weight` - вес из библиотеки онтологии
- Нормализация: Σw_i = 1.0

### 3. Созданы тесты

**Файл:** `backend/tests/test_ahp_weights_formula.py` (230 строк)

**5 тестов:**
1. `test_calculate_weights_with_formula` ✅
2. `test_calculate_weights_manual_check` ✅
3. `test_calculate_weights_from_library` ✅
4. `test_distance_to_weight_relationship` ✅
5. `test_default_distances` ✅

---

## Результаты тестов

### Тест 1: Формула с дефолтными весами

**Входные данные:**
```
school: 400м (5 мин)
clinic: 800м (10 мин)
sport: 1200м (15 мин)
```

**Результат:**
```
INFO: Using default weights (library disabled)
INFO: Normalized weights (sum=1.000000):
  - education: 0.379747   (37.97%)
  - medical: 0.113924     (11.39%)
  - sport: 0.075949       (7.59%)
  - retail_msp: 0.303797  (30.38%)
  - jobs: 0.126582        (12.66%)
```

✅ **Сумма = 1.0**
✅ **Веса зависят от расстояния**

---

### Тест 2: Формула с библиотекой весов

**Входные данные:**
```
school: 400м (5 мин)
clinic: 800м (10 мин)
sport: 1500м (18.75 мин)
```

**Результат:**
```
INFO: Using weights from ontology library:
  {
    'education': 0.499386,    # ИЗ БИБЛИОТЕКИ (не 0.25!)
    'medical': 0.258325,      # ИЗ БИБЛИОТЕКИ (не 0.15!)
    'sport': 0.133971,        # ИЗ БИБЛИОТЕКИ
    ...
  }

INFO: Normalized weights (sum=1.000000):
  - education: 0.669935   (66.99%)  ← Самый высокий!
  - medical: 0.173274     (17.33%)
  - sport: 0.047927       (4.79%)
  - retail_msp: 0.080570  (8.06%)
  - jobs: 0.028294        (2.83%)
```

✅ **Веса ИЗ БИБЛИОТЕКИ применены (не константы!)**
✅ **Образование 66.99% вместо 37.97%**
✅ **Формула w_i = distance^(-1) × object_weight работает**

---

## Сравнение: Дефолт vs Библиотека

| Критерий | Дефолт | Библиотека | Изменение |
|----------|--------|------------|-----------|
| Образование | 37.97% | **66.99%** | +76% |
| Медицина | 11.39% | **17.33%** | +52% |
| Спорт | 7.59% | **4.79%** | -37% |
| Ритейл | 30.38% | **8.06%** | -73% |
| Работа | 12.66% | **2.83%** | -78% |

**Вывод:** Библиотека весов значительно изменяет приоритеты!

---

## Проверка обратной пропорциональности

**Тест:** Расстояние × 2 → Вес ÷ 2

**Результат:**
```
Образование (близко 400м): 0.379747
Образование (далеко 800м): 0.239238
Соотношение: 1.59x  ← С учетом нормализации
```

✅ **Вес обратно пропорционален расстоянию**

---

## Критические изменения в коде

### До (НЕПРАВИЛЬНО):

```python
# ❌ Жестко закодированные расстояния
DISTANCE_WEIGHTS = {
    "education": 5,
    "medical": 10,
    ...
}

# ❌ Всегда одни и те же веса
def calculate_weights(self, ahp_result):
    for criterion in self.DISTANCE_WEIGHTS:
        distance = self.DISTANCE_WEIGHTS[criterion]  # Константа!
        weight = 0.2  # Константа!
```

### После (ПРАВИЛЬНО):

```python
# ✅ Реальные расстояния участка
plot_infrastructure = {
    "school_distance_m": 800,  # Фактическое расстояние
    "clinic_distance_m": 1500,
    ...
}

# ✅ Веса из библиотеки
matcher = WeightsMatcher()
object_weights = matcher.match_infrastructure_weights(plot_data)
# {"education": 0.499386, ...}  ← Из библиотеки!

# ✅ Формула из диссертации
distance_min = distance_m / 80  # Преобразование в минуты
final_weight = (1.0 / distance_min) * object_weight  # Формула!
```

---

## Логирование

Теперь система логирует откуда берутся веса:

```python
# Если используется библиотека:
INFO: Using weights from ontology library: {'education': 0.499386, ...}

# Если библиотека недоступна:
INFO: Using default weights (library disabled)

# После нормализации:
INFO: Normalized weights (sum=1.000000): {...}
```

---

## Прогресс проекта

✅ **ШАГ 1:** Библиотека весов (20%)
✅ **ШАГ 2:** Формула МАИ (40%)
⏳ **ШАГ 3:** Интеграция в F_соц (60%)
⏳ **ШАГ 4:** TepResult.infrastructure_distances (70%)
⏳ **ШАГ 5:** API endpoints (85%)
⏳ **ШАГ 6:** E2E тесты (100%)

**Текущий прогресс: 40%**

---

## Следующий шаг

### ШАГ 3: Интеграция в SocialEffectCalculator

**Изменить:** `backend/modules/social/effects.py` (строки 85-86)

```python
# ❌ БЫЛО:
weights = AHPWeightsCalculator.get_default_weights()

# ✅ ДОЛЖНО СТАТЬ:
ahp_calculator = AHPWeightsCalculator(use_neo4j=True)
weights = ahp_calculator.calculate_weights(
    plot_infrastructure={
        "school_distance_m": tep_result.infrastructure_distances.get("school", 800),
        "clinic_distance_m": tep_result.infrastructure_distances.get("clinic", 1500),
        ...
    },
    use_library=True
)
```

---

## Файлы изменены

1. `backend/modules/social/ahp_weights.py` - переписан метод `calculate_weights()`
2. `backend/tests/test_ahp_weights_formula.py` - 5 новых тестов

**Строк изменено:** ~150
**Тестов:** 5/5 PASSED ✅

---

## КРИТЕРИИ ПРИЕМКИ ШАГ 2

✅ Формула `w_i = distance^(-1) × object_weight` применена
✅ Константы `DISTANCE_WEIGHTS` удалены
✅ Метод `calculate_weights()` принимает реальные расстояния
✅ Веса загружаются из библиотеки (не константы)
✅ Нормализация: Σw_i = 1.0
✅ Логирование откуда берутся веса
✅ Тесты покрывают все сценарии
✅ Обратная пропорциональность работает

**ШАГ 2 ПОЛНОСТЬЮ ЗАВЕРШЕН ✅**

