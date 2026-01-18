# КРИТИЧНАЯ ЗАДАЧА: Парсинг полной финансовой модели

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🔴 КРИТИЧНЫЙ
**Статус:** К ВЫПОЛНЕНИЮ
**Время:** 6-8 часов

---

## Контекст

Обнаружен **ПРАВИЛЬНЫЙ** файл `Финмодель JOIS.xlsx`:
- **15 листов** (inputs, ФМ, Эффекты, РНГП, УПКС и т.д.)
- **399 строк** на листе ФМ
- **97 столбцов** (97 периодов!)
- **341 непустых строк**
- **ПОЛНОЦЕННАЯ финмодель** с кредитами, процентами, налогами, DCF, NPV, IRR, LLCR

---

## Задача

Извлечь **ВСЕ** данные из финансовой модели и интегрировать в backend.

---

## Структура файла

### Листы:
1. **Эффекты** — эффекты проекта
2. **Оценка участка** — оценка земельного участка
3. **inputs** — входные параметры
4. **ФМ** — основная финансовая модель (399 строк)
5. **Справка** — справочная информация
6. **Flags** — флаги
7. **>>>** — ?
8. **РНГП** — ?
9. **УПКС** — ?
10. **ЗИО** — ?
11. **МПП** — ?
12. **tech** — технические параметры
13. **check** — проверка
14. **Styles** — стили
15. **Проект_35000_без парковки_ЗАТО** — ?

---

## Ключевые данные (лист "ФМ")

### Timeline (Row 4-11):
- Начало периода
- Конец периода
- Длина периода
- № квартала
- № месяца
- № года
- Номер периода

### Технико-экономические параметры (Row 13-40):
- Площадь ЗУ (га): 2.28
- Часть ЗУ под ЗОУПТ: 0%
- Жилая площадь: 130,690 кв.м
- Коммерция: 1,199 кв.м
- и т.д.

### Финансовые показатели (Row 373-399):
- **Row 373**: Себестоимость до ввода = -29,024 млрд ₽
- **Row 379**: Чистая прибыль = **5,871 млрд ₽**
- **Row 380**: IRR = **2.57%**
- **Row 381**: Потребность в собственных средствах
- **Row 382**: Cash out = 6,016 млрд ₽
- **Row 383**: NPV = **2,746 млрд ₽**
- **Row 384**: Ставка дисконтирования = 20%
- **Row 386**: OCF + ICF = FCF
- **Row 387**: IRR (с OCF) = **2.92%**
- **Row 389**: NPV (с OCF) = **3,968 млрд ₽**
- **Row 399**: **LLCR = 1.20** (кредитное покрытие)

---

## Шаги выполнения

### Шаг 1: Парсинг листа "inputs" (входные параметры)

**Файл:** `disser/backend/parsers/parse_inputs.py`

**Извлечь:**
- Площадь участка
- Плотность застройки
- Цены за кв.м (жилая, коммерция)
- Ставки кредита
- Ставка дисконтирования
- Налоговые ставки
- Нормативы

**Формат output:** JSON

```json
{
  "site_area_ga": 2.28,
  "density": 2.5,
  "prices": {
    "residential": 130000,
    "commercial": 180000
  },
  "financing": {
    "loan_share": 0.70,
    "interest_rate": 0.12
  },
  "discount_rate": 0.20,
  "tax_rates": {
    "vat": 0.20,
    "profit_tax": 0.20,
    "property_tax": 0.02
  }
}
```

---

### Шаг 2: Парсинг листа "ФМ" (финансовая модель)

**Файл:** `disser/backend/parsers/parse_fm.py`

**Извлечь:**

#### Timeline (Row 4-11):
- Кварталы/месяцы
- Даты начала/конца
- 97 периодов

#### ТЭП (Row 13-70):
- Площадь ЗУ
- Жилая площадь
- Коммерческая площадь
- ГФА
- Коэффициенты

#### Revenue (Row 80-120):
- Доходы от продаж жилья (по периодам)
- Доходы от коммерции
- Итого выручка

#### CAPEX (Row 130-200):
- Расходы на строительство (по периодам)
- Земля
- Инфраструктура
- Soft costs

#### Financing (Row 210-280):
- Кредиты (drawdown по периодам)
- Проценты
- Погашение
- Остаток долга

#### Taxes (Row 290-330):
- НДС
- Налог на прибыль
- Налог на имущество

#### Cash Flow (Row 340-370):
- Operating CF
- Investing CF
- Financing CF
- Free Cash Flow

#### KPI (Row 373-399):
- Себестоимость
- Чистая прибыль
- IRR (2 варианта)
- NPV (2 варианта)
- Cash out
- LLCR

**Формат output:** JSON

```json
{
  "timeline": {
    "periods": 97,
    "quarters": ["Q1 2024", "Q2 2024", ...],
    "start_dates": [...],
    "end_dates": [...]
  },
  "tep": {
    "site_area_ga": 2.28,
    "residential_area": 130690,
    "commercial_area": 1199,
    "gfa": 150000
  },
  "revenue": {
    "by_period": [0, 0, 500000, ...],
    "total": 38000000000
  },
  "capex": {
    "by_period": [-1000000, -1500000, ...],
    "total": -29024000000
  },
  "financing": {
    "loan_drawdown": [0, 700000, ...],
    "interest": [0, 50000, ...],
    "repayment": [0, 0, 200000, ...],
    "balance": [0, 700000, ...]
  },
  "taxes": {
    "vat": [...],
    "profit_tax": [...],
    "property_tax": [...]
  },
  "cashflow": {
    "operating": [...],
    "investing": [...],
    "financing": [...],
    "free": [-1050000, -1575000, ...]
  },
  "kpi": {
    "total_cost": -29024000000,
    "net_profit": 5871157253,
    "irr": 0.0257,
    "npv": 2745916544,
    "cash_out": 6015944247,
    "llcr": 1.20
  }
}
```

---

### Шаг 3: Создать модель данных

**Файл:** `disser/backend/models/financial_model.py`

```python
from pydantic import BaseModel
from typing import List, Dict

class Timeline(BaseModel):
    periods: int
    quarters: List[str]
    start_dates: List[str]
    end_dates: List[str]

class TEP(BaseModel):
    site_area_ga: float
    residential_area: float
    commercial_area: float
    gfa: float

class Revenue(BaseModel):
    by_period: List[float]
    total: float

class CAPEX(BaseModel):
    by_period: List[float]
    total: float

class Financing(BaseModel):
    loan_drawdown: List[float]
    interest: List[float]
    repayment: List[float]
    balance: List[float]

class Taxes(BaseModel):
    vat: List[float]
    profit_tax: List[float]
    property_tax: List[float]

class CashFlow(BaseModel):
    operating: List[float]
    investing: List[float]
    financing: List[float]
    free: List[float]

class KPI(BaseModel):
    total_cost: float
    net_profit: float
    irr: float
    npv: float
    cash_out: float
    llcr: float

class FinancialModel(BaseModel):
    timeline: Timeline
    tep: TEP
    revenue: Revenue
    capex: CAPEX
    financing: Financing
    taxes: Taxes
    cashflow: CashFlow
    kpi: KPI
```

---

### Шаг 4: Loader для финмодели

**Файл:** `disser/backend/core/financial_model_loader.py`

```python
"""Загрузчик полной финансовой модели"""
from backend.parsers.parse_inputs import parse_inputs
from backend.parsers.parse_fm import parse_fm
from backend.models.financial_model import FinancialModel

def load_financial_model() -> FinancialModel:
    """Загрузить полную финансовую модель из Excel"""
    inputs = parse_inputs()
    fm_data = parse_fm()

    return FinancialModel(
        timeline=fm_data["timeline"],
        tep=fm_data["tep"],
        revenue=fm_data["revenue"],
        capex=fm_data["capex"],
        financing=fm_data["financing"],
        taxes=fm_data["taxes"],
        cashflow=fm_data["cashflow"],
        kpi=fm_data["kpi"]
    )

def get_kpi_summary() -> dict:
    """Получить краткую сводку KPI"""
    fm = load_financial_model()
    return {
        "npv": fm.kpi.npv,
        "irr": fm.kpi.irr,
        "llcr": fm.kpi.llcr,
        "net_profit": fm.kpi.net_profit
    }
```

---

### Шаг 5: API для финмодели

**Файл:** `disser/backend/api/routes_financial_model.py`

```python
"""API для полной финансовой модели"""
from fastapi import APIRouter
from backend.core.financial_model_loader import load_financial_model, get_kpi_summary

router = APIRouter(tags=["financial_model"])

@router.get("/financial-model/full")
def get_full_financial_model():
    """Получить полную финансовую модель"""
    return load_financial_model()

@router.get("/financial-model/kpi")
def get_kpi():
    """Получить KPI"""
    return get_kpi_summary()
```

Добавить в `main.py`:

```python
from backend.api import routes_financial_model
app.include_router(routes_financial_model.router, prefix="/api")
```

---

### Шаг 6: Тесты

**Файл:** `disser/backend/tests/test_financial_model_loader.py`

Тесты:
- `test_load_inputs()`
- `test_parse_fm()`
- `test_load_financial_model()`
- `test_kpi_values()` — проверка NPV, IRR, LLCR

---

## Критерии приемки

- [ ] Парсер inputs создан и работает
- [ ] Парсер ФМ создан и извлекает ВСЕ 399 строк
- [ ] Timeline извлечен (97 периодов)
- [ ] Revenue извлечен (по периодам)
- [ ] CAPEX извлечен (по периодам)
- [ ] Financing извлечен (кредиты, проценты, погашение)
- [ ] Taxes извлечены (НДС, налог на прибыль, налог на имущество)
- [ ] Cash Flow извлечен (OCF, ICF, FCF)
- [ ] KPI извлечены (NPV, IRR, LLCR, чистая прибыль)
- [ ] Модель данных создана (Pydantic)
- [ ] Loader работает
- [ ] API endpoints работают
- [ ] Тесты pass
- [ ] Linting чистый

---

## Файлы для создания

1. `disser/backend/parsers/parse_inputs.py` ← **СОЗДАТЬ**
2. `disser/backend/parsers/parse_fm.py` ← **СОЗДАТЬ**
3. `disser/backend/models/financial_model.py` ← **СОЗДАТЬ**
4. `disser/backend/core/financial_model_loader.py` ← **СОЗДАТЬ**
5. `disser/backend/api/routes_financial_model.py` ← **СОЗДАТЬ**
6. `disser/backend/tests/test_financial_model_loader.py` ← **СОЗДАТЬ**

---

## Время выполнения

- Шаг 1: Парсинг inputs — 1 час
- Шаг 2: Парсинг ФМ — 3 часа (большой объем!)
- Шаг 3: Модель данных — 30 мин
- Шаг 4: Loader — 30 мин
- Шаг 5: API — 30 мин
- Шаг 6: Тесты — 1 час

**Итого: 6-8 часов**

---

**ВАЖНО:** Это **ПОЛНОЦЕННАЯ финансовая модель** с кредитами, процентами, налогами, DCF, NPV, IRR, LLCR. Не упрощать!

