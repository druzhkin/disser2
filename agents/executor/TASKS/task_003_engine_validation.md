# 🧩 Task 003 — Финансовая модель: валидация расчёта и кредит/налоги

## 🎯 Цель

Доработать финансовый движок так, чтобы:

- Он сам рассчитывал полную финмодель (по нормативам, графику, ставке, структуре проекта), а не просто читал значения из Excel.
- Включал финансирование (кредит), налоги и cashflow с процентами.
- Экспортировал полный JSON для сверки с Excel-финмоделью.

---

## 🧠 Исходные данные

Проектные вводные берутся из Excel только для проверки.

**Файл:** `C:\dev\disser\Финмодель JOIS.xlsx`, лист ФМ.

**CAPEX (Расходы):** L180:AL180

**Revenue (Доходы):** Q228:AL228

**Net Profit (Прибыль):** L379:AL379

**NPV (в Excel):** строка L395

**Дисконт:** 20%

JSON должен соответствовать структуре `financial_model.json`.

---

## ⚙️ Этап 1. Аудит расчёта

Проверить текущий `backend/modules/finance/engine.py`.

Убедиться, что:

- CAPEX, Revenue, Net Profit, Cashflow рассчитываются, а не подставляются.
- Discount и Duration берутся из входных данных (`ProjectData`).
- Проверить, что формулы NPV, IRR, ROI совпадают с Excel.

---

## 💰 Этап 2. Реализация финансирования

Добавить модуль `backend/modules/finance/financing.py`:

```python
class FinancingModel:
    def __init__(self, rate_annual: float, share: float, duration_q: int):
        self.rate_q = (1 + rate_annual) ** 0.25 - 1
        self.share = share
        self.duration_q = duration_q

    def apply(self, cashflow: list[float]) -> list[float]:
        """Добавляет график процентов и возврат кредита в денежный поток."""
        # Пример: кредит = share * CAPEX
        # проценты выплачиваются каждый квартал
        pass
```

**Расчёт:**

- Кредит = CAPEX * financing_share
- Проценты = loan_balance * rate_q
- Погашение равномерно до конца проекта.
- Налог на прибыль = profit_before_tax * 0.20

---

## 📊 Этап 3. Экспорт JSON

После расчёта сохранить в `backend/reports/financial_model.json` структуру:

```json
{
  "inputs": {...},
  "cashflow": [ ... 18 кварталов ... ],
  "capex": [ ... ],
  "revenue": [ ... ],
  "profit": [ ... ],
  "kpi": { "npv": ..., "irr": ..., "roi": ..., "payback_q": ... }
}
```

Добавить флаг `"source": "backend-calculated"` чтобы отличать расчёт от парсинга Excel.

---

## 🧪 Этап 4. Проверка

- Сравнить рассчитанный JSON с Excel-финмоделью. Разница по каждому KPI ≤ 1 %.
- Проверить, что при `financing_share=0.0` результаты совпадают с моделью без кредита.
- Добавить unit-тест: `backend/tests/test_finance_engine_validation.py`

---

## 📤 Результат

Создать отчёт: `agents/executor/REPORTS/report_003_engine_validation.md`

со структурой:

```markdown
# Execution Report 003 — Finance Engine Validation

## Изменения
...

## Тестирование
...

## Результат
...
```

Watcher автоматически передаст его архитектору.
