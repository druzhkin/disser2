# МИКРО-ЗАДАЧА: Интеграция финмодели в main.py

**Дата:** 2025-11-19
**Архитектор:** AI Architect
**Приоритет:** 🟢 НИЗКИЙ
**Время:** 5 минут
**Статус:** К ВЫПОЛНЕНИЮ

---

## Задача

Добавить роутер финансовой модели в `main.py`.

---

## Файл

`disser/backend/main.py`

---

## Изменения

### Добавить импорт (после строки 9):

```python
from backend.api.routes_financial_model import router as financial_model_router
```

### Добавить роутер (после строки 24):

```python
app.include_router(financial_model_router, prefix="/api")
```

---

## Итоговый код

```python
#!/usr/bin/env python3
"""Основное FastAPI-приложение для API КРТ-планирования."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes_core import router as core_router
from backend.api.routes_finance import router as finance_router
from backend.api.routes_optimizer import router as optimizer_router
from backend.api.routes_financial_model import router as financial_model_router  # ← ДОБАВИТЬ

from backend.core.config import Config

app = FastAPI(title="KRT Planning System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(core_router, prefix="/api")
app.include_router(finance_router, prefix="/api")
app.include_router(optimizer_router, prefix="/api")
app.include_router(financial_model_router, prefix="/api")  # ← ДОБАВИТЬ


@app.get("/health")
def root_health():
    return {"status": "ok", "service": "krt-planning-system"}


@app.get("/api/health")
def api_health():
    return {"status": "ok", "service": "krt-planning-system"}
```

---

## Проверка

После интеграции:

```bash
# Перезапустить backend
cd disser
python -m uvicorn backend.main:app --reload

# Проверить endpoints
curl http://localhost:8000/api/financial-model/kpi
curl http://localhost:8000/api/financial-model/tep
curl http://localhost:8000/api/financial-model/timeline
```

**Ожидаемый результат:**

```json
{
  "npv": 2745916544.22,
  "irr": 0.0257,
  "llcr": 1.20,
  "net_profit": 5871157253.14
}
```

---

## Критерии приемки

- [ ] Импорт добавлен
- [ ] Роутер добавлен
- [ ] Backend перезапущен
- [ ] Endpoints работают
- [ ] Linting чистый

---

**Время:** 5 минут
**Сложность:** Тривиальная

