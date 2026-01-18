# Task 2025-11-19: Sprint 2.3 — API интеграция (МИНИМАЛЬНАЯ ВЕРСИЯ)

## Summary

Создать минимальный endpoint для демонстрации работы ТЭП + F_соц через API. Упрощенная версия — только базовый функционал без тестов и полной документации.

**ВАЖНО:** Это минимальная версия для быстрого завершения Sprint 2. Полная версия потом (если нужно).

## Analysis

### Цель

Быстро интегрировать готовые модули в API для демонстрации:
- TepCalculator работает ✅
- SocialEffectCalculator работает ✅
- Нужен простой endpoint для объединения

### Что НЕ делаем (экономим время)

- ❌ Полная валидация Pydantic
- ❌ 4 теста (только 2 базовых)
- ❌ Подробная документация
- ❌ Интеграция со старым finance API
- ❌ Обработка всех edge cases

**Время экономии:** 2 часа

---

## Actions

### 1. Создать минимальный endpoint

#### 1.1. Добавить в `backend/api/routes_finance.py`

```python
from backend.modules.tep import TepCalculator, TepInput
from backend.modules.social import SocialEffectCalculator, AHPWeightsCalculator

@router.post("/calc-with-social")
def calculate_with_social(
    land_area_ga: float,
    density: float,
    population: int,
    non_residential_ratio: float = 0.15
):
    """
    Расчет ТЭП + F_соц (минимальная версия для демо).

    Args:
        land_area_ga: Площадь участка (га)
        density: Плотность застройки
        population: Количество жителей
        non_residential_ratio: Доля нежилой [0, 0.5]

    Returns:
        Dict с ТЭП и F_соц
    """
    # 1. Рассчитать ТЭП
    tep_input = TepInput(
        land_area_ga=land_area_ga,
        density=density,
        population=population,
        non_residential_ratio=non_residential_ratio
    )
    tep_calc = TepCalculator()
    tep_result = tep_calc.calculate(tep_input)

    # 2. Рассчитать F_соц (с default весами)
    social_calc = SocialEffectCalculator()
    social_result = social_calc.calculate(tep_result)

    # 3. Вернуть результат
    return {
        "tep": tep_result.to_dict(),
        "social": social_result.to_dict(),
        "f_social": social_result.F_social
    }
```

**Всё!** Минимальный endpoint готов.

---

### 2. Добавить 2 базовых теста

#### 2.1. Создать `backend/tests/test_api_social_minimal.py`

```python
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_calc_with_social_basic():
    """Базовый запрос работает."""
    response = client.post(
        "/api/finance/calc-with-social",
        params={
            "land_area_ga": 10.0,
            "density": 2.0,
            "population": 5000,
            "non_residential_ratio": 0.15
        }
    )

    assert response.status_code == 200
    data = response.json()

    # Проверка структуры
    assert "tep" in data
    assert "social" in data
    assert "f_social" in data

    # F_соц в [0, 1]
    assert 0 <= data["f_social"] <= 1

def test_calc_with_social_components():
    """Компоненты F_соц присутствуют."""
    response = client.post(
        "/api/finance/calc-with-social",
        params={
            "land_area_ga": 12.5,
            "density": 2.5,
            "population": 6250
        }
    )

    assert response.status_code == 200
    data = response.json()

    # 5 компонентов F_соц
    components = data["social"]["components"]
    assert "education" in components
    assert "retail_msp" in components
    assert "jobs" in components
    assert "sport" in components
    assert "medical" in components
```

**Всё!** 2 теста достаточно для минимальной версии.

---

### 3. Краткая документация (опционально)

Если останется время, создать короткий пример в README:

```markdown
## API: Расчет ТЭП + F_соц

### Endpoint

```
POST /api/finance/calc-with-social
```

### Пример

```bash
curl -X POST "http://localhost:8000/api/finance/calc-with-social?land_area_ga=10.0&density=2.0&population=5000&non_residential_ratio=0.15"
```

### Response

```json
{
  "tep": {
    "areas": { "residential": 152437.5, ... },
    "jobs": { "total": 2344, "retail_msp_count": 300 },
    "social_infra": { "school_places": 625, ... }
  },
  "social": {
    "F_social": 0.426,
    "components": {
      "education": 0.625,
      "retail_msp": 0.6,
      "jobs": 0.469,
      "sport": 0.25,
      "medical": 0.313
    }
  },
  "f_social": 0.426
}
```
```

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint2_api_minimal.md`

**В отчёте должны быть:**

1. ✅ Endpoint `/api/finance/calc-with-social` создан
2. ✅ 2 теста pass
3. ✅ Пример curl запроса
4. ✅ Проверка работы интеграции

---

## Constraints

- **Max files:** 2 файла (routes_finance.py, test_api_social_minimal.py)
- **Минимализм:** Только необходимый функционал
- **No pytest run:** Только структура
- **Query params:** Вместо Pydantic моделей (проще)

---

## Acceptance Criteria

- [ ] Endpoint `/api/finance/calc-with-social` работает
- [ ] Принимает 4 параметра (land_area_ga, density, population, non_residential_ratio)
- [ ] Возвращает tep + social + f_social
- [ ] 2 теста написано
- [ ] Пример curl в отчете
- [ ] Нет linting-ошибок
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-19 (сегодня, 1-2 часа)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 2.1 — TepCalculator (DONE)
- ✅ Task 2.2 FINAL — F_соц (DONE)

**Блокирует задачи:**
- Нет (минимальная версия)

---

**Приоритет:** 🟡 P1 (быстро завершить Sprint 2)

**Сложность:** Easy (1-2 часа)

**Важность:** Демо для показа работы модулей

