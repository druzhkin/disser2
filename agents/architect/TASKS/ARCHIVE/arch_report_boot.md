# Архитектурный аудит проекта — Task 001: Boot

**Дата:** 2025-11-18  
**Аналитик:** Architect Agent  
**Статус:** Критические проблемы выявлены

---

## 1. Общая оценка

### Текущее состояние

Проект содержит **критическую дублировку архитектуры** с конфликтующими фреймворками:

- **Flask** (`disser/backend/core/main.py`) — порт 5003
- **FastAPI** (`disser/main.py`) — порт 8000
- **FastAPI** (`disser/backend/main.py`) — порт неопределён
- **2 дубликата финансового движка:**
  - `disser/app/finance/engine.py` (устаревший)
  - `disser/backend/core/finance_engine.py` (актуальный)
  - `disser/backend/modules/finance/engine.py` (ещё один вариант)

**Результат:** система **не запускается** из-за конфликта зависимостей и неопределённости точки входа.

---

## 2. Найденные проблемы

### 🟥 Критические (блокируют запуск)

#### 2.1. Конфликт фреймворков

**Файлы:**
- `disser/backend/core/main.py` — Flask app
- `disser/main.py` — FastAPI app
- `disser/backend/main.py` — FastAPI app (частичный дубликат)

**Проблема:**
- Flask требует `flask`, `flask-cors`
- FastAPI требует `fastapi`, `uvicorn`
- `disser/requirements.txt` содержит ТОЛЬКО FastAPI
- `disser/backend/requirements.txt` НЕ СУЩЕСТВУЕТ
- Flask-код импортирует `backend.core.main.create_app()` которая возвращает Flask app
- FastAPI роутеры в `disser/api/*` используют `APIRouter`
- Flask роутеры в `disser/backend/api/*` используют `Blueprint`

**Последствия:**
```
ImportError: cannot import name 'Flask' from 'flask'
ModuleNotFoundError: No module named 'flask'
```

#### 2.2. Дублирование финансового движка

**Файлы:**
1. `disser/app/finance/engine.py` — 275 строк, функции `run_model`, `optimize_project`
2. `disser/backend/core/finance_engine.py` — 472 строки, функция `run_financial_model`
3. `disser/backend/modules/finance/engine.py` — 478 строк, функции `run_full_model`, `load_input_data`, `export_model`

**Импорты используют:**
- `disser/backend/modules/finance/validator.py:211` → `from .engine import run_full_model`
- `disser/backend/modules/finance/__init__.py:3` → `from .engine import run_full_model, load_input_data, export_model`
- `disser/backend/modules/finance/facade.py:9` → `from .engine import run_full_model, load_input_data`
- `disser/backend/modules/finance/optimizer.py:5` → `from .engine import run_financial_model`

**Проблема:**
- 3 разных движка с разными сигнатурами
- `optimizer.py` импортирует `run_financial_model`, но в `engine.py` есть `run_full_model`
- Несовместимые интерфейсы ввода-вывода

#### 2.3. Конфликт API routes

**Flask routes** (`disser/backend/api/routes_*.py`):
- `routes_finance.py` (Flask Blueprint)
- `routes_ahp.py`
- `routes_core.py`
- `routes_map.py`
- `routes_ontology.py`
- `routes_tep.py`
- `routes_validation.py`

**FastAPI routes** (`disser/api/*`):
- `finance_routes.py` (APIRouter)
- `map_routes.py`
- `ontology_routes.py`
- `optimizer_routes.py`

**Проблема:**
- `disser/backend/api/routes_finance.py` — НЕ СУЩЕСТВУЕТ (но импортируется в Flask app)
- `disser/api/finance_routes.py` — существует, но использует `backend.core.finance_engine` (не `modules.finance.engine`)

#### 2.4. Frontend API несоответствие

**Frontend конфигурация:**
- `frontend/src/services/api.ts:10` — `baseURL: "http://127.0.0.1:5175/api"`
- `frontend/src/api/client.ts:4` — `VITE_API_BASE_URL || '/api'`

**Backend endpoints:**
- Flask: `http://0.0.0.0:5003/api`
- FastAPI (main.py): `http://0.0.0.0:8000/api` (нет префикса, роутеры без prefix)
- FastAPI (backend/main.py): `http://0.0.0.0:???/api` (порт не указан)

**Проблема:**
- Frontend ожидает порт **5175** (не запущен)
- Backend использует порты **5003** (Flask) или **8000** (FastAPI)
- CORS настроен на `localhost:5173` (Vite dev server)
- Нет единой точки входа

#### 2.5. Отсутствие engine.py

**Файл:** `disser/app/finance/engine.py`

**Статус:** Устаревший, дублирует `backend/core/finance_engine.py`

**Использование:** НЕТ (см. задачу `task_20251118_engine_analysis.md`)

**Проблема:** Должен быть удалён, но не проверено использование в старых тестах.

---

### 🟧 Важные (неверные расчёты)

#### 2.6. Несовместимость схем данных

**Finance API routes:**
- `disser/backend/api/routes_finance.py` — импортирует `core.finance_engine.run_financial_model`
  - Принимает: `FinanceInput(timeline, sales, capex)` с атрибутами объекта
  - Возвращает: `{"irr": float, "npv": float, "before": {...}, "after": {...}}`

- `disser/backend/modules/finance/engine.py` — функция `run_full_model`
  - Принимает: `Dict` с ключами `project`, `economics`, `schedule`, `financing`
  - Возвращает: `{"meta": {...}, "geometry": {...}, "series": {...}, "kpi": {...}}`

- `disser/api/finance_routes.py` (FastAPI)
  - Вызывает: `core.finance_engine.run_financial_model(data)`
  - НО! `finance_engine.py` ожидает объект с `.timeline`, `.sales`, `.capex` атрибутами
  - А FastAPI передаёт `FinanceInput(BaseModel)` без этих полей в схеме

**Проблема:** Схемы данных не синхронизированы между API слоями.

#### 2.7. Tests используют несуществующие endpoints

**Тесты:**
- `backend/tests/test_finance_calc.py:31` → `POST http://localhost:5003/api/finance/calc`
- `backend/tests/system/test_final_flow_quarterly.py:26` → `POST /api/finance/calc_quarterly`
- `backend/tests/test_perf.py:42` → `POST http://localhost:5003/api/finance/calc`

**Реальные endpoints:**
- Flask app регистрирует `routes_finance.py` с префиксом `/api`
- Но `backend/api/routes_finance.py` — НЕ СУЩЕСТВУЕТ в `disser/backend/api/`
- Есть только `disser/api/finance_routes.py` (FastAPI)

**Проблема:** Тесты обращаются к несуществующим эндпоинтам.

---

### 🟨 Второстепенные (структура, логирование)

#### 2.8. Дублирование зависимостей

**Файлы:**
- `disser/requirements.txt` — 5 строк (FastAPI, numpy, scipy, pydantic)
- `disser/backend/requirements.txt` — 10 строк (FastAPI, pandas, openpyxl, loguru, multipart)

**Проблема:**
- Разные версии пакетов
- `disser/requirements.txt` — FastAPI==0.104.1, numpy==1.24.3
- `disser/backend/requirements.txt` — FastAPI>=0.104.1, numpy>=1.24.3
- Flask не указан НИГДЕ, но используется в `backend/core/main.py`

#### 2.9. Структура проекта избыточна

**Директории:**
```
disser/
  ├── api/                  # FastAPI routes (4 файла)
  ├── app/finance/          # Устаревший движок (engine.py)
  ├── backend/
  │   ├── api/              # Flask routes (7 файлов)
  │   ├── core/
  │   │   ├── main.py       # Flask app
  │   │   ├── finance_engine.py  # Движок v1
  │   ├── modules/finance/
  │   │   ├── engine.py     # Движок v2
  │   ├── tests/            # 33 теста
  ├── main.py               # FastAPI app v1
  ├── backend/main.py       # FastAPI app v2 (дубликат)
```

**Проблема:**
- 3 уровня вложенности для одного проекта
- Дублирование `main.py` на 2 уровнях
- Нет чёткого разделения: какой фреймворк главный?

#### 2.10. Отсутствие .env файла

**Конфигурация:**
- `backend/core/config.py` читает переменные окружения (`os.getenv`)
- Но `.env` файл НЕ СУЩЕСТВУЕТ
- Дефолтные значения:
  - `HOST=0.0.0.0`
  - `PORT=5003`
  - `CORS_ORIGINS=http://localhost:5173`

**Проблема:**
- Нет централизованной конфигурации
- Frontend настроен на порт 5175, backend на 5003

---

## 3. Рекомендации

### Архитектурные решения

#### A. Выбрать единый фреймворк

**Вариант 1 (рекомендуемый): FastAPI**
- Современный, async-ready
- Автодокументация OpenAPI
- Лучшая типизация (Pydantic)
- Удалить Flask полностью

**Вариант 2: Flask**
- Стабильный, проверенный
- Удалить FastAPI routes
- Добавить Flask в requirements.txt

**Решение:** FastAPI (т.к. основной код уже на FastAPI, Flask-слой неполный)

#### B. Консолидировать финансовый движок

**Действие:**
1. Удалить `disser/app/finance/engine.py` (устаревший)
2. Выбрать основной движок:
   - **Вариант A**: `backend/core/finance_engine.py` (472 строки, полный TEP+Fin)
   - **Вариант B**: `backend/modules/finance/engine.py` (478 строк, полный с financing)
3. Перенести все импорты на выбранный движок
4. Удалить дубликаты

**Рекомендация:** Использовать `backend/modules/finance/engine.py` (более полный, с экспортом JSON)

#### C. Унифицировать структуру проекта

**Целевая структура:**
```
disser/
  ├── backend/
  │   ├── api/              # Все API routes (FastAPI)
  │   ├── core/             # Config, logger, utils
  │   ├── modules/
  │   │   ├── finance/      # Финансовый движок (единственный)
  │   │   ├── ahp/
  │   │   ├── ontology/
  │   │   ├── map/
  │   │   ├── tep/
  │   ├── models/           # Pydantic models
  │   ├── tests/
  │   ├── main.py           # Единственная точка входа (FastAPI)
  │   └── requirements.txt
  ├── frontend/
  ├── docker-compose.yml
  ├── .env
  └── README.md
```

**Удалить:**
- `disser/main.py` (дубликат)
- `disser/api/` (переместить в `backend/api/`)
- `disser/app/` (устаревший код)
- `disser/backend/backend/` (если есть вложенность)

---

## 4. Список задач для Исполнителя

### 🟥 Критические (блокеры запуска)

#### Задача 1: Удалить Flask, оставить FastAPI

**Файл:** `disser/backend/core/main.py`  
**Проблема:** Flask app конфликтует с FastAPI  
**Решение:**
1. Удалить файл `disser/backend/core/main.py`
2. Удалить все импорты `from backend.core.main import create_app`
3. Проверить, что тесты не используют Flask test client

**Критерий приёмки:**
- `grep -r "from flask" backend/` → 0 результатов
- `grep -r "create_app" backend/` → 0 результатов
- Backend запускается без ошибок импорта Flask

---

#### Задача 2: Консолидировать точку входа

**Файлы:**
- `disser/main.py` (FastAPI, порт 8000)
- `disser/backend/main.py` (FastAPI, частичный)
- `disser/run_backend.py` (импортирует Flask app)

**Проблема:** 3 точки входа, непонятно какую использовать

**Решение:**
1. Удалить `disser/main.py`
2. Обновить `disser/backend/main.py`:
   ```python
   from fastapi import FastAPI
   from fastapi.middleware.cors import CORSMiddleware
   
   # Импортируем все роутеры
   from backend.api.routes_finance import router as finance_router
   from backend.api.routes_ahp import router as ahp_router
   from backend.api.routes_core import router as core_router
   from backend.api.routes_map import router as map_router
   from backend.api.routes_ontology import router as ontology_router
   from backend.api.routes_tep import router as tep_router
   from backend.api.routes_validation import router as validation_router
   
   app = FastAPI(title="KRT Planning System", version="1.0.0")
   
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:5173"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   
   # Регистрируем роутеры
   app.include_router(core_router, prefix="/api")
   app.include_router(finance_router, prefix="/api")
   app.include_router(ahp_router, prefix="/api")
   app.include_router(ontology_router, prefix="/api")
   app.include_router(tep_router, prefix="/api")
   app.include_router(map_router, prefix="/api")
   app.include_router(validation_router, prefix="/api")
   
   @app.get("/health")
   def health_check():
       return {"status": "ok", "service": "krt-planning-system"}
   
   if __name__ == "__main__":
       import uvicorn
       uvicorn.run(app, host="0.0.0.0", port=8000)
   ```

3. Обновить `disser/run_backend.py`:
   ```python
   import sys
   import os
   sys.path.insert(0, os.path.dirname(__file__))
   
   from backend.main import app
   
   if __name__ == "__main__":
       import uvicorn
       uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
   ```

4. Обновить `start.sh:10`:
   ```bash
   python run_backend.py &
   ```

**Критерий приёмки:**
- `python run_backend.py` запускает сервер на порту 8000
- `curl http://localhost:8000/health` → `{"status":"ok"}`
- Нет конфликтов импортов

---

#### Задача 3: Конвертировать Flask routes в FastAPI

**Проблема:** `backend/api/routes_*.py` используют Flask Blueprint, но нужен FastAPI

**Решение:**

Для каждого файла в `disser/backend/api/`:

**3.1. routes_finance.py**

**Текущий код (Flask):**
```python
from flask import Blueprint, request, jsonify
bp = Blueprint("finance", __name__)

@bp.route("/finance/calc", methods=["POST"])
def calc_finance():
    data = request.get_json()
    # ...
    return jsonify(result)
```

**Новый код (FastAPI):**
```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(tags=["finance"])

class FinanceCalcRequest(BaseModel):
    # Определить схему на основе существующих тестов
    timeline: dict
    sales: dict
    capex: dict

@router.post("/finance/calc")
async def calc_finance(request: FinanceCalcRequest):
    try:
        from backend.modules.finance.engine import run_full_model
        result = run_full_model(input_data=request.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Аналогично конвертировать:**
- `routes_ahp.py`
- `routes_core.py`
- `routes_map.py`
- `routes_ontology.py`
- `routes_tep.py`
- `routes_validation.py`

**Критерий приёмки:**
- Все роутеры используют `APIRouter` вместо `Blueprint`
- Тесты проходят с новыми эндпоинтами
- Нет импортов `flask`

---

#### Задача 4: Консолидировать финансовый движок

**Файлы:**
- `disser/app/finance/engine.py` (удалить)
- `disser/backend/core/finance_engine.py` (оставить как legacy)
- `disser/backend/modules/finance/engine.py` (главный)

**Проблема:** `optimizer.py:5` импортирует `run_financial_model`, но в `engine.py` есть `run_full_model`

**Решение:**

**4.1. Проверить импорты:**
```bash
grep -r "from .engine import" backend/modules/finance/
grep -r "from backend.core.finance_engine import" backend/
```

**4.2. Унифицировать интерфейс в `backend/modules/finance/engine.py`:**
```python
# Добавить алиас для обратной совместимости
def run_financial_model(data):
    """Alias for run_full_model (legacy compatibility)"""
    return run_full_model(input_data=data)
```

**4.3. Удалить устаревший модуль:**
```bash
rm disser/app/finance/engine.py
```

**4.4. Обновить импорты в:**
- `backend/modules/finance/optimizer.py:5`
- `backend/modules/finance/validator.py:211`
- `backend/modules/finance/facade.py:9`
- `backend/api/routes_finance.py` (после конвертации в FastAPI)

**Критерий приёмки:**
- `disser/app/finance/engine.py` удалён
- Все импорты указывают на `backend.modules.finance.engine`
- Тесты проходят
- `python -m pytest backend/tests/test_finance*.py` → PASS

---

#### Задача 5: Синхронизировать порты frontend-backend

**Файлы:**
- `frontend/src/services/api.ts:10` → порт 5175
- `frontend/src/api/client.ts:4` → переменная `VITE_API_BASE_URL`
- `backend/main.py` → порт 8000

**Проблема:** Frontend ожидает порт 5175, backend на 8000

**Решение:**

**5.1. Обновить `.env` (создать файл):**
```env
# Backend
HOST=0.0.0.0
PORT=8000
DEBUG=true
CORS_ORIGINS=http://localhost:5173

# Frontend
VITE_API_BASE_URL=http://localhost:8000/api
```

**5.2. Обновить `frontend/src/services/api.ts:10`:**
```typescript
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api",
  timeout: 15000,
});
```

**5.3. Обновить `frontend/src/api/client.ts:4`:**
```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
```

**5.4. Обновить `frontend/.env.development` (создать):**
```env
VITE_API_BASE_URL=http://localhost:8000/api
```

**5.5. Обновить `start.sh:24`:**
```bash
echo "🔧 Backend: http://localhost:8000"
```

**Критерий приёмки:**
- Backend запускается на порту 8000
- Frontend подключается к `http://localhost:8000/api`
- CORS настроен корректно (`http://localhost:5173`)
- `curl http://localhost:8000/api/health` → успешный ответ

---

### 🟧 Важные (после запуска)

#### Задача 6: Унифицировать схемы данных finance API

**Файл:** `backend/api/routes_finance.py` (после конвертации)

**Проблема:** Разные схемы входных данных между `finance_engine.py` и `modules/finance/engine.py`

**Решение:**

**6.1. Создать `backend/models/finance.py`:**
```python
from pydantic import BaseModel, Field
from typing import Dict, Optional

class ProjectData(BaseModel):
    """Unified project input schema"""
    site_area_ha: float = Field(..., description="Site area in hectares")
    far: float = Field(..., description="Floor Area Ratio")
    structure: Dict[str, float] = Field(..., description="Structure breakdown (res, com, soc)")
    sellable_coef: Dict[str, float] = Field(..., description="Sellable coefficients")
    price_per_m2: Dict[str, float] = Field(..., description="Prices per m2")
    cost_per_m2: float = Field(..., description="Construction cost per m2")
    infra_cost_per_m2: float = Field(..., description="Infrastructure cost per m2")
    discount_rate_annual: float = Field(0.12, description="Annual discount rate")
    duration_q: int = Field(20, description="Project duration in quarters")
    
    # Optional schedule
    schedule: Optional[Dict] = None
    financing: Optional[Dict] = None
```

**6.2. Обновить `routes_finance.py`:**
```python
from backend.models.finance import ProjectData

@router.post("/finance/calc")
async def calc_finance(request: ProjectData):
    from backend.modules.finance.engine import run_full_model
    
    # Convert to dict format expected by engine
    input_data = {
        "project": {
            "name": "API Request",
            "site_area_ha": request.site_area_ha,
            "far": request.far,
            "structure": request.structure,
            "sellable_coef": request.sellable_coef,
            "duration_q": request.duration_q
        },
        "economics": {
            "price_per_m2": request.price_per_m2,
            "cost_per_m2": request.cost_per_m2,
            "infra_cost_per_m2": request.infra_cost_per_m2,
            "discount_rate_annual": request.discount_rate_annual
        },
        "schedule": request.schedule or {},
        "financing": request.financing or {}
    }
    
    result = run_full_model(input_data=input_data)
    return result
```

**Критерий приёмки:**
- Swagger UI (`/docs`) показывает корректную схему
- Тесты передают данные в новом формате
- Нет ошибок валидации Pydantic

---

#### Задача 7: Обновить тесты под FastAPI

**Файлы:**
- `backend/tests/test_finance_calc.py`
- `backend/tests/system/test_final_flow_quarterly.py`
- `backend/tests/test_perf.py`

**Проблема:** Тесты используют порт 5003 (Flask) и старые схемы

**Решение:**

**7.1. Обновить BASE_URL в тестах:**
```python
BASE_URL = "http://localhost:8000/api"
```

**7.2. Обновить структуру запросов в соответствии с новой схемой (Task 6)**

**7.3. Использовать TestClient FastAPI вместо requests:**
```python
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_finance_calc():
    response = client.post("/api/finance/calc", json={...})
    assert response.status_code == 200
```

**Критерий приёмки:**
- `pytest backend/tests/test_finance*.py -v` → все тесты PASS
- Тесты не требуют запущенного сервера (используют TestClient)

---

### 🟨 Второстепенные (улучшения)

#### Задача 8: Создать единый requirements.txt

**Файлы:**
- `disser/requirements.txt` (5 строк)
- `disser/backend/requirements.txt` (10 строк)

**Проблема:** Дублирование зависимостей

**Решение:**

**8.1. Объединить в `backend/requirements.txt`:**
```txt
# FastAPI
fastapi>=0.104.1
uvicorn[standard]>=0.24.0
pydantic>=2.5.3

# Data processing
numpy>=1.24.3
scipy>=1.11.4
pandas>=2.1.4

# Excel
openpyxl>=3.1.2

# Utilities
loguru>=0.7.2
python-multipart>=0.0.6

# Testing
pytest>=7.4.3
httpx>=0.25.2
```

**8.2. Удалить `disser/requirements.txt`**

**8.3. Обновить `README.md`:**
```bash
pip install -r backend/requirements.txt
```

**Критерий приёмки:**
- `pip install -r backend/requirements.txt` устанавливает все зависимости
- Нет дублирующих файлов

---

#### Задача 9: Документировать структуру проекта

**Файл:** `README.md` (обновить)

**Решение:**

Добавить секцию:

```markdown
## Структура проекта

```
disser/
├── backend/
│   ├── api/              # FastAPI routes (finance, ahp, map, ontology, tep)
│   ├── core/             # Конфигурация, логирование, утилиты
│   ├── modules/          # Бизнес-логика (finance, ahp, ontology, map, tep)
│   ├── models/           # Pydantic модели (запросы/ответы API)
│   ├── tests/            # Unit и integration тесты
│   ├── main.py           # Точка входа FastAPI приложения
│   └── requirements.txt  # Python зависимости
├── frontend/             # React + TypeScript UI
│   ├── src/
│   │   ├── api/          # API клиент
│   │   ├── components/   # React компоненты
│   │   ├── pages/        # Страницы приложения
│   │   └── store/        # Zustand стейт
│   └── package.json      # Node.js зависимости
├── run_backend.py        # Скрипт запуска backend
├── start.sh              # Скрипт запуска всей системы
└── docker-compose.yml    # Docker конфигурация
```

## Запуск системы

### Локально

1. **Backend:**
```bash
cd backend
pip install -r requirements.txt
cd ..
python run_backend.py
```

2. **Frontend:**
```bash
cd frontend
npm install
npm run dev
```

3. **Всё сразу:**
```bash
./start.sh
```

### Docker

```bash
docker-compose up --build
```

## API Документация

Swagger UI: http://localhost:8000/docs
```

**Критерий приёмки:**
- README содержит актуальную структуру
- Инструкции запуска корректны

---

#### Задача 10: Настроить логирование

**Файл:** `backend/core/logger.py`

**Проблема:** Использует `loguru`, но не настроен для production

**Решение:**

**10.1. Обновить `backend/core/logger.py`:**
```python
import sys
from loguru import logger
from pathlib import Path

# Удаляем дефолтный handler
logger.remove()

# Console handler
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# File handler
logs_dir = Path(__file__).parent.parent / "logs"
logs_dir.mkdir(exist_ok=True)

logger.add(
    logs_dir / "backend_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="7 days",
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
)

def get_logger(name: str):
    """Get logger with specific name"""
    return logger.bind(name=name)
```

**10.2. Использовать в API routes:**
```python
from backend.core.logger import get_logger

log = get_logger("finance_api")

@router.post("/finance/calc")
async def calc_finance(request: ProjectData):
    log.info("Finance calc request received")
    try:
        result = run_full_model(...)
        log.info(f"Finance calc completed: NPV={result['kpi']['npv']:.0f}")
        return result
    except Exception as e:
        log.error(f"Finance calc failed: {e}")
        raise
```

**Критерий приёмки:**
- Логи пишутся в `backend/logs/backend_YYYY-MM-DD.log`
- Console показывает INFO+ сообщения
- Файл содержит DEBUG сообщения
- Ротация работает

---

## 5. Порядок выполнения

**Порядок критический! Выполнять последовательно:**

1. ✅ Задача 1: Удалить Flask (разблокирует импорты)
2. ✅ Задача 4: Консолидировать финансовый движок (разблокирует API)
3. ✅ Задача 3: Конвертировать Flask routes в FastAPI (создаёт API слой)
4. ✅ Задача 2: Консолидировать точку входа (создаёт запускаемое приложение)
5. ✅ Задача 5: Синхронизировать порты (связывает frontend-backend)
6. ✅ Задача 6: Унифицировать схемы данных (стабилизирует API контракт)
7. ✅ Задача 7: Обновить тесты (проверка корректности)
8. ✅ Задача 8: Создать единый requirements.txt (упрощение установки)
9. ✅ Задача 9: Документировать структуру (для пользователей)
10. ✅ Задача 10: Настроить логирование (observability)

---

## 6. Проверка после выполнения

### Checklist запуска:

```bash
# 1. Установка зависимостей
cd backend
pip install -r requirements.txt
cd ..

# 2. Запуск backend
python run_backend.py &
sleep 3

# 3. Проверка health endpoint
curl http://localhost:8000/health
# Ожидается: {"status":"ok","service":"krt-planning-system"}

# 4. Запуск frontend
cd frontend
npm install
npm run dev &
sleep 5

# 5. Проверка frontend
curl http://localhost:5173
# Ожидается: HTML страница

# 6. Проверка API интеграции
curl -X POST http://localhost:8000/api/finance/calc \
  -H "Content-Type: application/json" \
  -d @backend/tests/fixtures/valid_project.json
# Ожидается: JSON с kpi, geometry, series

# 7. Запуск тестов
cd backend
pytest tests/test_finance*.py -v
# Ожидается: все тесты PASS

# 8. Проверка Swagger UI
open http://localhost:8000/docs
# Ожидается: OpenAPI документация с эндпоинтами
```

### Критерии успеха:

- ✅ Backend запускается без ошибок на порту 8000
- ✅ Frontend запускается на порту 5173
- ✅ `/health` endpoint отвечает 200 OK
- ✅ `/api/finance/calc` принимает запросы и возвращает корректный JSON
- ✅ Frontend успешно делает запросы к backend
- ✅ CORS ошибок нет
- ✅ Все тесты проходят
- ✅ Swagger UI доступен и показывает все эндпоинты

---

## 7. Дополнительные заметки

### Риски:

1. **Миграция Flask → FastAPI может сломать существующие интеграции**
   - Митигация: Сохранить Flask код в ветке `backup/flask-routes`

2. **Изменение схем данных может сломать frontend**
   - Митигация: Обновить TypeScript контракты в `frontend/src/api/contracts.ts`

3. **Консолидация engine.py может выявить скрытые зависимости**
   - Митигация: Прогнать все тесты после каждого изменения

### Следующие шаги (после Task 001):

- **Task 002:** Рефакторинг `optimize_project` (см. `task_20251118_engine_analysis.md`)
- **Task 003:** Интеграция Excel parser с финансовым движком
- **Task 004:** E2E тестирование полного потока frontend → backend → Excel
- **Task 005:** Deployment настройка (Docker, CI/CD)

---

**КОНЕЦ ОТЧЁТА**

Отчёт готов для копирования в Coder Agent.

