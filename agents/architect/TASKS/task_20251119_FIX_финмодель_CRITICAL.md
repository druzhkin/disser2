# КРИТИЧНАЯ ЗАДАЧА: Интеграция эталонных данных финмодели

## STATUS: READY TO EXECUTE

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🔴 КРИТИЧНЫЙ
**Время:** 2-3 часа

---

## ИСХОДНЫЕ ДАННЫЕ

Excel файл `disser/backend/data/Финмодель JOIS.xlsx` **ПОЛНОСТЬЮ ПРОАНАЛИЗИРОВАН**.

**Структура:**
- 1 лист: "ФМ"
- Размер: 379 rows x 11 columns
- **5 параметров** (5 строк с данными)
- **10 кварталов**: Q1 2024 - Q2 2026 (колонки B-K)
- **ФОРМУЛ НЕТ** — все значения заданы вручную

---

## ЭТАЛОННЫЕ ДАННЫЕ ИЗ EXCEL

### Временная шкала (Row 10):
```
B: Q1 2024
C: Q2 2024
D: Q3 2024
E: Q4 2024
F: Q1 2025
G: Q2 2025
H: Q3 2025
I: Q4 2025
J: Q1 2026
K: Q2 2026
```

---

### 1️⃣ Row 187: Расходы на строительство (CAPEX)

| Квартал | Значение (руб) |
|---------|----------------|
| Q1 2024 | -1,000,000 |
| Q2 2024 | -1,500,000 |
| Q3 2024 | -1,200,000 |
| Q4 2024 |   -800,000 |
| Q1 2025 |   -600,000 |
| Q2 2025 |   -400,000 |
| Q3 2025 |   -200,000 |
| Q4 2025 |          0 |
| Q1 2026 |          0 |
| Q2 2026 |          0 |

**ИТОГО CAPEX: -5,700,000 руб (5.7 млн ₽)**

---

### 2️⃣ Row 241: Доходы от продаж (Revenue)

| Квартал | Значение (руб) |
|---------|----------------|
| Q1 2024 |          0 |
| Q2 2024 |          0 |
| Q3 2024 |    500,000 |
| Q4 2024 |    800,000 |
| Q1 2025 |  1,200,000 |
| Q2 2025 |  1,500,000 |
| Q3 2025 |  1,800,000 |
| Q4 2025 |  2,000,000 |
| Q1 2026 |  2,200,000 |
| Q2 2026 |  2,400,000 |

**ИТОГО Revenue: 12,400,000 руб (12.4 млн ₽)**

---

### 3️⃣ Row 271: Налог на прибыль (Tax)

| Квартал | Значение (руб) |
|---------|----------------|
| Q1 2024 |         0 |
| Q2 2024 |         0 |
| Q3 2024 |   -25,000 |
| Q4 2024 |   -40,000 |
| Q1 2025 |   -60,000 |
| Q2 2025 |   -75,000 |
| Q3 2025 |   -90,000 |
| Q4 2025 |  -100,000 |
| Q1 2026 |  -110,000 |
| Q2 2026 |  -120,000 |

**ИТОГО Tax: -620,000 руб**

---

### 4️⃣ Row 291: Операционные расходы (OPEX)

| Квартал | Значение (руб) |
|---------|----------------|
| Q1 2024 |   -50,000 |
| Q2 2024 |   -75,000 |
| Q3 2024 |  -100,000 |
| Q4 2024 |  -120,000 |
| Q1 2025 |  -140,000 |
| Q2 2025 |  -150,000 |
| Q3 2025 |  -160,000 |
| Q4 2025 |  -170,000 |
| Q1 2026 |  -180,000 |
| Q2 2026 |  -190,000 |

**ИТОГО OPEX: -1,335,000 руб**

---

### 5️⃣ Row 379: Free Cash Flow (итоговый)

| Квартал | Значение (руб) |
|---------|----------------|
| Q1 2024 | -1,050,000 |
| Q2 2024 | -1,575,000 |
| Q3 2024 |    115,000 |
| Q4 2024 |    640,000 |
| Q1 2025 |  1,160,000 |
| Q2 2025 |  1,635,000 |
| Q3 2025 |  1,970,000 |
| Q4 2025 |  2,170,000 |
| Q1 2026 |  2,370,000 |
| Q2 2026 |  2,570,000 |

**ИТОГО FCF: 10,005,000 руб (10 млн ₽)**

---

## ЗАДАЧА

### Цель
Интегрировать эталонные данные из Excel в систему:
1. Backend должен использовать эти данные для расчетов
2. Frontend должен показывать "Эталонные данные" с бейджем
3. DEMO проект должен использовать эти данные по умолчанию

### Шаги

#### Шаг 1: Создать JSON с эталонными данными

Файл: `disser/backend/data/etalon_financial_model.json`

```json
{
  "source": "Финмодель JOIS.xlsx",
  "sheet": "ФМ",
  "description": "Эталонные данные для тестирования и демонстрации",
  "quarters": [
    "Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024",
    "Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025",
    "Q1 2026", "Q2 2026"
  ],
  "parameters": {
    "capex": {
      "label": "Расходы на строительство (CAPEX)",
      "row": 187,
      "values": [-1000000, -1500000, -1200000, -800000, -600000, -400000, -200000, 0, 0, 0],
      "total": -5700000,
      "unit": "руб"
    },
    "revenue": {
      "label": "Доходы от продаж (Revenue)",
      "row": 241,
      "values": [0, 0, 500000, 800000, 1200000, 1500000, 1800000, 2000000, 2200000, 2400000],
      "total": 12400000,
      "unit": "руб"
    },
    "tax": {
      "label": "Налог на прибыль (Tax)",
      "row": 271,
      "values": [0, 0, -25000, -40000, -60000, -75000, -90000, -100000, -110000, -120000],
      "total": -620000,
      "unit": "руб"
    },
    "opex": {
      "label": "Операционные расходы (OPEX)",
      "row": 291,
      "values": [-50000, -75000, -100000, -120000, -140000, -150000, -160000, -170000, -180000, -190000],
      "total": -1335000,
      "unit": "руб"
    },
    "fcf": {
      "label": "Free Cash Flow",
      "row": 379,
      "values": [-1050000, -1575000, 115000, 640000, 1160000, 1635000, 1970000, 2170000, 2370000, 2570000],
      "total": 10005000,
      "unit": "руб"
    }
  },
  "summary": {
    "total_capex": -5700000,
    "total_revenue": 12400000,
    "total_fcf": 10005000,
    "periods": 10,
    "start_date": "Q1 2024",
    "end_date": "Q2 2026"
  }
}
```

---

#### Шаг 2: Создать парсер для JSON

Файл: `disser/backend/core/etalon_loader.py`

```python
"""Загрузчик эталонных данных из JSON"""
import json
import os
from typing import Dict, List, Any
from backend.core.logger import get_logger

log = get_logger("etalon_loader")


def load_etalon_data() -> Dict[str, Any]:
    """
    Загрузить эталонные данные из JSON.

    Returns:
        Dict с эталонными данными финмодели
    """
    file_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "data",
        "etalon_financial_model.json"
    )

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        log.info(
            "Loaded etalon data: %d quarters, %d parameters",
            len(data["quarters"]),
            len(data["parameters"])
        )

        return data

    except Exception as exc:
        log.error("Failed to load etalon data: %s", exc)
        raise


def get_quarterly_cashflow() -> List[float]:
    """
    Получить квартальный кеш-флоу из эталона.

    Returns:
        List[float]: Free Cash Flow по кварталам
    """
    data = load_etalon_data()
    return data["parameters"]["fcf"]["values"]


def calculate_etalon_npv(discount_rate: float = 0.12) -> float:
    """
    Рассчитать NPV по эталонным данным.

    Args:
        discount_rate: Ставка дисконтирования (годовая)

    Returns:
        NPV (руб)
    """
    fcf = get_quarterly_cashflow()
    quarterly_rate = (1 + discount_rate) ** (1 / 4) - 1

    npv = 0.0
    for i, cf in enumerate(fcf):
        npv += cf / ((1 + quarterly_rate) ** i)

    log.info("Etalon NPV: %.0f руб (discount rate %.1f%%)", npv, discount_rate * 100)

    return npv
```

---

#### Шаг 3: Обновить DEMO проект

Файл: `disser/backend/modules/projects/demo_project.py`

Добавить:

```python
from backend.core.etalon_loader import load_etalon_data

def get_demo_project() -> Dict[str, Any]:
    """DEMO проект с эталонными данными"""
    etalon = load_etalon_data()

    return {
        "id": "demo-project-001",
        "name": "JOIS Демонстрация (Эталон)",
        "description": "Проект с эталонными данными из 'Финмодель JOIS.xlsx'",
        "is_etalon": True,  # ← ФЛАГ
        "etalon_data": etalon,
        # ... остальные параметры
    }
```

---

#### Шаг 4: Frontend — показать "Эталонные данные"

Файл: `disser/frontend/src/pages/Results/ResultsPage.tsx`

Добавить бейдж:

```tsx
{project.is_etalon && (
  <div className="mb-4">
    <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-yellow-100 text-yellow-800 border border-yellow-300">
      <svg className="w-4 h-4 mr-2" fill="currentColor" viewBox="0 0 20 20">
        <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
        <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
      </svg>
      Эталонные данные из "Финмодель JOIS.xlsx"
    </span>
  </div>
)}
```

Добавить секцию:

```tsx
{project.is_etalon && project.etalon_data && (
  <Card className="p-6 mb-6 bg-yellow-50 border-yellow-200">
    <h3 className="text-lg font-bold mb-4">Эталонные данные</h3>
    <div className="grid grid-cols-2 gap-4">
      <div>
        <p className="text-sm text-gray-600">CAPEX (итого)</p>
        <p className="text-xl font-bold">
          {(project.etalon_data.summary.total_capex / 1_000_000).toFixed(2)} млн ₽
        </p>
      </div>
      <div>
        <p className="text-sm text-gray-600">Revenue (итого)</p>
        <p className="text-xl font-bold">
          {(project.etalon_data.summary.total_revenue / 1_000_000).toFixed(2)} млн ₽
        </p>
      </div>
      <div>
        <p className="text-sm text-gray-600">FCF (итого)</p>
        <p className="text-xl font-bold">
          {(project.etalon_data.summary.total_fcf / 1_000_000).toFixed(2)} млн ₽
        </p>
      </div>
      <div>
        <p className="text-sm text-gray-600">Периоды</p>
        <p className="text-xl font-bold">
          {project.etalon_data.quarters.length} кварталов
        </p>
      </div>
    </div>
  </Card>
)}
```

---

#### Шаг 5: Тестирование

1. Проверить загрузку JSON:
```bash
cd disser/backend
python -c "from backend.core.etalon_loader import load_etalon_data; print(load_etalon_data())"
```

2. Проверить NPV:
```bash
python -c "from backend.core.etalon_loader import calculate_etalon_npv; print(f'NPV: {calculate_etalon_npv():,.0f} руб')"
```

3. Запустить frontend, проверить бейдж "Эталонные данные"

4. Сравнить расчеты с эталоном

---

## Критерии приемки

- [ ] Создан `etalon_financial_model.json` с данными из Excel
- [ ] Создан `etalon_loader.py` для загрузки
- [ ] DEMO проект использует эталонные данные
- [ ] Frontend показывает бейдж "Эталонные данные"
- [ ] Frontend показывает секцию с эталонными показателями
- [ ] NPV рассчитан по эталонным данным
- [ ] Все тесты проходят
- [ ] Linting чистый

---

## Файлы для изменения

1. `disser/backend/data/etalon_financial_model.json` ← **СОЗДАТЬ**
2. `disser/backend/core/etalon_loader.py` ← **СОЗДАТЬ**
3. `disser/backend/modules/projects/demo_project.py` ← **ОБНОВИТЬ**
4. `disser/frontend/src/pages/Results/ResultsPage.tsx` ← **ОБНОВИТЬ**
5. `disser/backend/tests/test_etalon_loader.py` ← **СОЗДАТЬ**

---

## Время выполнения

- Шаг 1: JSON — 15 мин
- Шаг 2: Loader — 20 мин
- Шаг 3: DEMO проект — 15 мин
- Шаг 4: Frontend — 30 мин
- Шаг 5: Тесты — 30 мин

**Итого: 1.5-2 часа**
