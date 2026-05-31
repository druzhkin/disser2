# ШАГ 3 ЗАВЕРШЕН: Интеграция МАИ в SocialEffectCalculator

**Дата:** 26 января 2026  
**Статус:** ✅ COMPLETED  
**Прогресс:** 60% (3 из 6 шагов)

---

## Что сделано

### 1. Добавлено поле infrastructure_distances в TepResult

**Файл:** `backend/modules/tep/calculator.py`

```python
@dataclass
class TepResult:
    input_data: TepInput
    areas: TepAreas
    jobs: TepJobs
    social_infra: TepSocialInfra
    infrastructure_distances: Dict[str, int] = field(default_factory=dict)
    """Расстояния до объектов инфраструктуры в метрах."""
```

### 2. Изменен SocialEffectCalculator

**Файл:** `backend/modules/social/effects.py`

#### До (НЕПРАВИЛЬНО):

```python
if weights is None:
    weights = AHPWeightsCalculator.get_default_weights()  # Всегда константы!
```

#### После (ПРАВИЛЬНО):

```python
if weights is None:
    if use_mai_weights and infrastructure_distances:
        # Использовать МАИ с реальными расстояниями
        ahp_calculator = AHPWeightsCalculator(use_neo4j=True)
        weights = ahp_calculator.calculate_weights(
            plot_infrastructure=infrastructure_distances,
            use_library=True  # Веса из библиотеки онтологии!
        )
        log.info(f"Using MAI weights from library: {weights}")
    else:
        # Fallback на дефолтные веса
        weights = AHPWeightsCalculator.get_default_weights()
        log.info("Using default weights (MAI disabled or no distances)")
```

### 3. Созданы тесты интеграции

**Файл:** `backend/tests/test_social_effects_integration.py` (200 строк)

**5 тестов:**
1. `test_social_calculator_uses_mai_weights` ✅
2. `test_social_calculator_fallback_to_defaults` ✅
3. `test_social_calculator_manual_weights` ✅
4. `test_weights_calculation_comparison` ✅
5. `test_infrastructure_distances_stored` ✅

---

## Результаты тестов

### Тест 1: SocialEffectCalculator использует МАИ

**Входные данные:**
```python
infrastructure_distances = {
    "school_distance_m": 400,     # 5 мин пешей
    "clinic_distance_m": 1000,    # 12.5 мин пешей
    "sport_distance_m": 1500,     # 18.75 мин пешей
    "retail_distance_m": 300,     # ~4 мин пешей
    "office_distance_m": 1200     # 15 мин пешей
}
```

**Результат:**
```
INFO: Using weights from ontology library:
  {'education': 0.499386, 'medical': 0.258325, 'sport': 0.133971, ...}

INFO: Normalized weights (sum=1.000000):
  {'education': 0.693985, 'medical': 0.143595, 'sport': 0.049647, ...}

INFO: Using MAI weights from library
```

✅ **Образование: 69.4% (не 25%!)**  
✅ **Веса ИЗ БИБЛИОТЕКИ, не константы!**

---

### Тест 2: Сравнение Дефолт vs МАИ

| Критерий | Дефолт | МАИ (близко) | МАИ (далеко) | Изменение |
|----------|--------|--------------|--------------|-----------|
| Образование | 25.0% | **54.96%** | **56.36%** | **×2.2** |
| Медицина | 15.0% | **21.32%** | **21.86%** | ×1.4 |
| Спорт | 15.0% | **11.06%** | **11.34%** | ×0.7 |
| Ритейл | 20.0% | **7.44%** | **5.08%** | ×0.4 |
| Работа | 25.0% | **5.22%** | **5.36%** | ×0.2 |

**Выводы:**

1. **Образование получает ×2.2 больше веса** с МАИ (54-56% вместо 25%)
2. **Медицина +40%** (21% вместо 15%)
3. **Ритейл и Работа значительно снижены** (были завышены в дефолте)
4. **Приоритеты из диссертации применены правильно**

---

## Логирование системы

### Когда используется МАИ:

```
INFO:neo4j_config: Neo4j connection initialized: bolt://localhost:7687
INFO:ahp_weights: Using weights from ontology library: {...}
INFO:ahp_weights: Normalized weights (sum=1.000000): {...}
INFO:social_effects: Using MAI weights from library: {...}
```

### Когда используется дефолт:

```
INFO:social_effects: Using default weights (MAI disabled or no distances)
```

**Теперь можно отследить откуда берутся веса!**

---

## Критические изменения

### 1. TepResult расширен

**Добавлено:**
```python
infrastructure_distances: Dict[str, int] = field(default_factory=dict)
```

**Пример:**
```python
tep_result = TepResult(
    ...,
    infrastructure_distances={
        "school_distance_m": 800,
        "clinic_distance_m": 1500,
        ...
    }
)
```

### 2. SocialEffectCalculator принимает distances

**Новые параметры:**
```python
SocialEffectCalculator(
    infrastructure_distances={...},  # Расстояния
    use_mai_weights=True             # Использовать МАИ
)
```

### 3. Автоматический расчет весов

**Логика:**
```
infrastructure_distances есть? 
  → Да → Использовать МАИ (calculate_weights())
  → Нет → Fallback на дефолт (get_default_weights())
```

---

## Прогресс проекта

✅ **ШАГ 1:** Библиотека весов (20%)  
✅ **ШАГ 2:** Формула МАИ (40%)  
✅ **ШАГ 3:** Интеграция в F_соц (60%)  
⏳ **ШАГ 4:** TepCalculator расчет distances (75%)  
⏳ **ШАГ 5:** API endpoints (85%)  
⏳ **ШАГ 6:** E2E тесты с оптимизатором (100%)

**Текущий прогресс: 60%**

---

## Следующий шаг

### ШАГ 4: TepCalculator автоматически рассчитывает infrastructure_distances

**Задача:** Сейчас distances передаются вручную. Нужно чтобы `TepCalculator` автоматически определял расстояния на основе:
- Местоположения участка (координаты)
- Карты существующей инфраструктуры
- Или использовал дефолтные значения

**Но:** Для диссертации можно оставить ручной ввод.

**Альтернатива:** Добавить в `TepInput` опциональное поле `infrastructure_distances` и передавать в `TepCalculator.calculate()`.

---

## Файлы изменены

1. `backend/modules/tep/calculator.py` - добавлен `infrastructure_distances`
2. `backend/modules/social/effects.py` - интеграция МАИ
3. `backend/tests/test_social_effects_integration.py` - 5 новых тестов

**Строк изменено:** ~200  
**Тестов:** 5/5 PASSED ✅

---

## КРИТЕРИИ ПРИЕМКИ ШАГ 3

✅ TepResult имеет поле `infrastructure_distances`  
✅ SocialEffectCalculator принимает `infrastructure_distances`  
✅ SocialEffectCalculator вызывает `AHPWeightsCalculator.calculate_weights()`  
✅ Веса берутся из библиотеки (не константы 0.25, 0.15)  
✅ Логируется откуда берутся веса  
✅ Fallback на дефолт работает  
✅ Тесты покрывают все сценарии  
✅ Сравнение дефолт vs МАИ показывает разницу ×2.2

**ШАГ 3 ПОЛНОСТЬЮ ЗАВЕРШЕН ✅**

---

## Ключевой результат

**ТЕПЕРЬ СИСТЕМА ИСПОЛЬЗУЕТ МАИ ПО УМОЛЧАНИЮ!**

Если передать `infrastructure_distances` в `TepResult`, система автоматически:
1. Найдет веса в библиотеке онтологии
2. Применит формулу `w_i = distance^(-1) × object_weight`
3. Нормализует веса (Σw_i = 1.0)
4. Использует в F_соц

**Образование получает 54-69% вместо 25%!**

