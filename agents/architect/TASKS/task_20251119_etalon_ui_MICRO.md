# МИКРО-ЗАДАЧА: UI для эталонных данных

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🟡 СРЕДНИЙ
**Время:** 30 минут
**Статус:** К ВЫПОЛНЕНИЮ

---

## Контекст

Backend готов:
- ✅ `etalon_financial_model.json` создан
- ✅ `etalon_loader.py` работает
- ✅ Тесты pass

**Осталось:** Показать эталонные данные на фронте.

---

## Задача

Добавить UI для отображения эталонных данных на странице Results.

---

## Шаги

### Шаг 1: Добавить бейдж "Эталонные данные"

**Файл:** `disser/frontend/src/pages/Results/ResultsPage.tsx`

**Где:** В начале страницы, перед основными блоками

**Код:**

```tsx
{/* Бейдж эталонных данных */}
{project?.is_etalon && (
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

---

### Шаг 2: Добавить секцию с эталонными показателями

**Файл:** `disser/frontend/src/pages/Results/ResultsPage.tsx`

**Где:** После бейджа, перед основными финансовыми показателями

**Код:**

```tsx
{/* Секция эталонных данных */}
{project?.is_etalon && project?.etalon_data && (
  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 mb-6">
    <h3 className="text-lg font-bold mb-4 text-gray-800">
      📊 Эталонные данные (из Excel)
    </h3>

    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* CAPEX */}
      <div className="bg-white rounded-lg p-4 border border-yellow-300">
        <p className="text-sm text-gray-600 mb-1">CAPEX (итого)</p>
        <p className="text-2xl font-bold text-red-600">
          {(Math.abs(project.etalon_data.summary.total_capex) / 1_000_000).toFixed(2)} млн ₽
        </p>
        <p className="text-xs text-gray-500 mt-1">
          {project.etalon_data.summary.periods} кварталов
        </p>
      </div>

      {/* Revenue */}
      <div className="bg-white rounded-lg p-4 border border-yellow-300">
        <p className="text-sm text-gray-600 mb-1">Revenue (итого)</p>
        <p className="text-2xl font-bold text-green-600">
          {(project.etalon_data.summary.total_revenue / 1_000_000).toFixed(2)} млн ₽
        </p>
        <p className="text-xs text-gray-500 mt-1">
          Доходы от продаж
        </p>
      </div>

      {/* FCF */}
      <div className="bg-white rounded-lg p-4 border border-yellow-300">
        <p className="text-sm text-gray-600 mb-1">Free Cash Flow (итого)</p>
        <p className="text-2xl font-bold text-blue-600">
          {(project.etalon_data.summary.total_fcf / 1_000_000).toFixed(2)} млн ₽
        </p>
        <p className="text-xs text-gray-500 mt-1">
          {project.etalon_data.summary.start_date} - {project.etalon_data.summary.end_date}
        </p>
      </div>
    </div>

    {/* Подробности */}
    <div className="mt-4 pt-4 border-t border-yellow-300">
      <details className="text-sm">
        <summary className="cursor-pointer font-medium text-gray-700 hover:text-gray-900">
          📋 Детализация по кварталам
        </summary>
        <div className="mt-3 space-y-2">
          <p className="text-xs text-gray-600">
            <strong>Источник:</strong> {project.etalon_data.source}, лист "{project.etalon_data.sheet}"
          </p>
          <p className="text-xs text-gray-600">
            <strong>Кварталы:</strong> {project.etalon_data.quarters.join(', ')}
          </p>
          <p className="text-xs text-gray-600">
            <strong>Параметры:</strong> CAPEX (Row 187), Revenue (Row 241), Tax (Row 271), OPEX (Row 291), FCF (Row 379)
          </p>
        </div>
      </details>
    </div>
  </div>
)}
```

---

### Шаг 3: Добавить mock данные (для тестирования)

**Файл:** `disser/frontend/src/app/store/projectStore.ts`

**Где:** В DEMO проект

**Код:**

```typescript
// Импорт
import etalonData from '../../../backend/data/etalon_financial_model.json';

// В DEMO проект
const DEMO_PROJECT = {
  id: 'demo-001',
  name: 'JOIS Демонстрация (Эталон)',
  description: 'Проект с эталонными данными из "Финмодель JOIS.xlsx"',
  is_etalon: true,  // ← ФЛАГ
  etalon_data: etalonData,  // ← ДАННЫЕ
  // ... остальные поля
};
```

**Альтернатива:** Если импорт JSON не работает, можно загрузить через API:

```typescript
// В projectStore.ts
const loadEtalonData = async () => {
  try {
    const response = await fetch('/api/etalon/data');
    return await response.json();
  } catch (error) {
    console.error('Failed to load etalon data:', error);
    return null;
  }
};
```

---

### Шаг 4 (опционально): API endpoint для эталонных данных

**Файл:** `disser/backend/api/routes_etalon.py` ← **СОЗДАТЬ**

```python
"""API для эталонных данных."""

from fastapi import APIRouter, HTTPException
from backend.core.etalon_loader import load_etalon_data
from backend.core.logger import get_logger

router = APIRouter(tags=["etalon"])
log = get_logger("routes_etalon")


@router.get("/etalon/data")
def get_etalon_data():
    """
    Получить эталонные данные из JSON.

    Returns:
        Dict с эталонными данными финмодели
    """
    try:
        data = load_etalon_data()
        log.info("Etalon data requested")
        return data
    except Exception as exc:
        log.error("Failed to load etalon data: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))
```

**Файл:** `disser/backend/main.py`

Добавить:

```python
from backend.api import routes_etalon

app.include_router(routes_etalon.router, prefix="/api")
```

---

## Тестирование

### 1. Проверка бейджа

1. Запустить frontend: `npm run dev`
2. Открыть: http://localhost:5173/results
3. Проверить наличие желтого бейджа "Эталонные данные"

### 2. Проверка секции

1. Убедиться, что показана секция с 3 показателями (CAPEX, Revenue, FCF)
2. Значения должны быть:
   - CAPEX: 5.70 млн ₽
   - Revenue: 12.40 млн ₽
   - FCF: 10.01 млн ₽

### 3. Проверка детализации

1. Кликнуть на "Детализация по кварталам"
2. Убедиться, что показаны кварталы и источник данных

---

## Критерии приемки

- [ ] Бейдж "Эталонные данные" показан на Results странице
- [ ] Секция с 3 показателями показана
- [ ] Значения корректны (5.7, 12.4, 10.0 млн ₽)
- [ ] Детализация раскрывается
- [ ] DEMO проект имеет флаг `is_etalon: true`
- [ ] Linting чистый

---

## Файлы для изменения

1. `disser/frontend/src/pages/Results/ResultsPage.tsx` ← **ОБНОВИТЬ**
2. `disser/frontend/src/app/store/projectStore.ts` ← **ОБНОВИТЬ** (опционально)
3. `disser/backend/api/routes_etalon.py` ← **СОЗДАТЬ** (опционально)
4. `disser/backend/main.py` ← **ОБНОВИТЬ** (если создан routes_etalon)

---

## Время выполнения

- Шаг 1: Бейдж — 5 мин
- Шаг 2: Секция — 15 мин
- Шаг 3: Mock данные — 5 мин
- Шаг 4: API (опционально) — 10 мин
- Тестирование — 10 мин

**Итого: 30-45 минут**

---

**Примечание:** Если `project.is_etalon` или `project.etalon_data` не определены, компоненты просто не покажутся (безопасное поведение).

