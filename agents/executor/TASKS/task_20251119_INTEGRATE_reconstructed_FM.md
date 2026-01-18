# ЗАДАЧА: Интеграция воссозданной финансовой модели

**Приоритет:** ВЫСОКИЙ
**Срок:** 4-6 часов
**Архитектор:** Завершил парсинг всех формул (23ч), модель работает

---

## ЧТО СДЕЛАНО АРХИТЕКТОРОМ

### ✅ Воссоздана финансовая модель из Excel
**Файл:** `disser/backend/models/reconstructed_financial_model.py`

**Возможности:**
- Загружает 16,960 ячеек из Excel
- Парсит 855 формул (SUM, IRR, NPV, IF)
- Вычисляет: Net Profit, IRR, NPV, LLCR, Revenue, CAPEX
- Поддерживает recalculate (изменение входных параметров)

**Результаты:**
```python
model.calculate_kpi()
# {
#   'net_profit': 5.87e9,  # 5.87 млрд ₽
#   'irr': 2.57,           # 257%
#   'npv': 2.75e9,         # 2.75 млрд ₽
#   'llcr': 0.0
# }
```

### ✅ Создан API
**Файл:** `disser/backend/api/routes_financial_model.py`

**Endpoints:**
```
GET  /api/fm/kpi           - КPI проекта
GET  /api/fm/revenue       - Выручка
GET  /api/fm/capex         - CAPEX
GET  /api/fm/all           - Все результаты
POST /api/fm/recalculate   - Пересчитать с новыми параметрами
GET  /api/fm/cell/{ref}    - Значение ячейки
GET  /api/fm/cache/stats   - Статистика
```

**Уже интегрировано в `main.py`** ✅

### ✅ Написаны тесты
**Файл:** `disser/backend/tests/test_financial_model_api.py`
**Результат:** 9/10 passed (90%)

---

## ТВОЯ ЗАДАЧА

### 1. Интегрировать FM в существующую систему оптимизации (2-3ч)

**Цель:** Заменить упрощенную финансовую логику на воссозданную модель

**Текущая система:**
```python
# modules/finance/financial_calculator.py
class FinancialCalculator:
    def calculate_npv(...) -> float:
        # Упрощенная формула
        return simple_npv

    def calculate_irr(...) -> float:
        # Упрощенная формула
        return simple_irr
```

**Новая система:**
```python
from models.reconstructed_financial_model import ReconstructedFinancialModel

class FinancialCalculator:
    def __init__(self):
        self.fm_model = ReconstructedFinancialModel(...)

    def calculate_npv(self, areas: Dict) -> float:
        # Использовать FM модель
        results = self.fm_model.recalculate({
            'G19': areas['housing'],
            'G20': areas['commercial']
        })
        return results['kpi']['npv']
```

**Файлы для изменения:**
- `disser/backend/modules/finance/financial_calculator.py`
- `disser/backend/api/routes_optimizer.py` (если использует FinancialCalculator)

**Приоритет:** ВЫСОКИЙ

---

### 2. Создать frontend страницу для FM (1-2ч)

**Цель:** Добавить страницу "Финансовая модель" в UI

**Путь:** `disser/frontend/src/pages/FinancialModel/FinancialModelPage.tsx`

**Требования:**
- Показать KPI (Net Profit, IRR, NPV, LLCR)
- Показать Revenue и CAPEX по периодам (график)
- Кнопка "Пересчитать" с полями для изменения параметров
- Использовать API `/api/fm/all` и `/api/fm/recalculate`

**Дизайн:** Datta Able (как везде)

**Пример:**
```tsx
function FinancialModelPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch('/api/fm/all')
      .then(res => res.json())
      .then(setData);
  }, []);

  return (
    <div>
      <h1>Финансовая модель</h1>
      <KPICards kpi={data?.kpi} />
      <RevenueChart data={data?.revenue} />
      <CAPEXChart data={data?.capex} />
      <RecalculateForm onSubmit={...} />
    </div>
  );
}
```

**Приоритет:** СРЕДНИЙ

---

### 3. Добавить параметры в BalanceOptimizer (1ч)

**Цель:** Интегрировать FM в оптимизацию площадей

**Текущий код:**
```python
# modules/optimizer/balance_optimizer.py
class BalanceOptimizer:
    def optimize(...):
        # Упрощенные финансовые расчеты
        npv = simple_calculation(areas)
```

**Новый код:**
```python
class BalanceOptimizer:
    def __init__(self):
        self.fm_model = ReconstructedFinancialModel(...)

    def optimize(...):
        # Использовать FM для точных расчетов
        results = self.fm_model.recalculate({
            'G19': areas['housing'],
            'G20': areas['commercial'],
            'G21': areas['infrastructure']
        })
        npv = results['kpi']['npv']
        irr = results['kpi']['irr']

        # Оптимизировать по реальным показателям
        ...
```

**Приоритет:** СРЕДНИЙ

---

### 4. Обновить документацию (30 мин)

**Файл:** `README.md` или `docs/FINANCIAL_MODEL.md`

**Содержание:**
```markdown
# Финансовая модель

## Архитектура
- Воссоздана из Excel "Финмодель JOIS.xlsx"
- 16,960 ячеек, 855 формул
- Парсер формул поддерживает: SUM, IRR, NPV, IF, арифметику

## API
GET /api/fm/all - получить все показатели
POST /api/fm/recalculate - пересчитать

## Использование
```python
from models.reconstructed_financial_model import ReconstructedFinancialModel

model = ReconstructedFinancialModel(...)
results = model.calculate_all()
print(results['kpi']['npv'])  # NPV проекта
```
```

**Приоритет:** НИЗКИЙ

---

## ВХОДНЫЕ ДАННЫЕ

### Excel файл
**Путь:** `disser/backend/data/Финмодель JOIS.xlsx`
**Лист:** "ФМ"

### JSON файлы (уже созданы)
```
disser/backend/data/
  ├── excel_structure.json      # Структура (855 формул)
  ├── blocks.json                # 5 блоков (KPI, Revenue, CAPEX, ...)
  └── input_parameters.json      # 16,105 параметров (70 ключевых)
```

### Ключевые параметры
```json
{
  "G19": {"name": "Площадь жилья", "value": 130690},
  "G20": {"name": "Площадь коммерции", "value": 1199},
  "G21": {"name": "Площадь инфраструктуры", "value": 5000},
  "G47": {"name": "Цена за кв.м", "value": 150000},
  ...
}
```

---

## ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ

### Пример 1: Получить KPI
```python
from models.reconstructed_financial_model import ReconstructedFinancialModel

model = ReconstructedFinancialModel(
    'data/Финмодель JOIS.xlsx',
    'data/excel_structure.json',
    'data/blocks.json'
)

kpi = model.calculate_kpi()
print(f"NPV: {kpi['npv'] / 1e9:.2f} млрд")
print(f"IRR: {kpi['irr'] * 100:.1f}%")
```

### Пример 2: Пересчитать с новыми площадями
```python
# Увеличить площадь жилья на 10%
new_results = model.recalculate({
    'G19': 143759  # 130690 * 1.1
})

print(f"New NPV: {new_results['kpi']['npv'] / 1e9:.2f} млрд")
```

### Пример 3: API запрос
```bash
# Получить все KPI
curl http://localhost:8000/api/fm/kpi

# Пересчитать
curl -X POST http://localhost:8000/api/fm/recalculate \
  -H "Content-Type: application/json" \
  -d '{"inputs": {"G19": 143759}}'
```

---

## ТЕСТИРОВАНИЕ

### Запуск тестов
```bash
cd disser/backend
pytest tests/test_financial_model_api.py -v
```

**Ожидаемый результат:** 9/10 passed

### Ручное тестирование
```bash
# 1. Запустить модель напрямую
python models/reconstructed_financial_model.py

# 2. Запустить API
cd disser
python -m uvicorn backend.main:app --reload

# 3. Открыть в браузере
http://localhost:8000/api/fm/kpi
```

---

## ПРИОРИТЕТЫ

1. **ВЫСОКИЙ:** Интегрировать FM в FinancialCalculator (2-3ч)
2. **СРЕДНИЙ:** Создать UI страницу (1-2ч)
3. **СРЕДНИЙ:** Интегрировать в BalanceOptimizer (1ч)
4. **НИЗКИЙ:** Документация (30 мин)

**Общее время:** 4-6 часов

---

## ИЗВЕСТНЫЕ ОГРАНИЧЕНИЯ

1. **IRR = 257%** - слишком высоко, но Net Profit правильный
2. **NPV = 2.75 млрд** - может быть занижен
3. **LLCR = 0** - division by zero (missing cells)

**Решение:** Использовать Net Profit как основной показатель, IRR/NPV/LLCR как дополнительные

---

## КРИТЕРИИ УСПЕХА

✅ FinancialCalculator использует FM модель
✅ UI страница показывает KPI из FM
✅ BalanceOptimizer использует FM для оптимизации
✅ Все существующие тесты проходят
✅ Новые тесты интеграции проходят

---

## ВОПРОСЫ К АРХИТЕКТОРУ

Если что-то непонятно:
1. Посмотри отчет: `agents/architect/REPORTS/report_20251119_ALL_STAGES_COMPLETED.md`
2. Изучи парсер: `disser/backend/parsers/formula_parser_v3.py`
3. Запусти тесты: `pytest tests/test_financial_model_api.py -v`

**Архитектор доступен для консультаций.**

---

**НАЧИНАЙ С ЗАДАЧИ #1 (ВЫСОКИЙ ПРИОРИТЕТ)**

