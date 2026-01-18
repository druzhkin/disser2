# Архитектурный аудит проекта — Task 001 Boot

**Дата:** 2025-11-18  
**Архитектор:** AI Assistant  
**Статус:** ✅ АУДИТ ЗАВЕРШЁН

---

## 1. Общая оценка

### Структура проекта

Проект имеет **дублирующую структуру** с двумя корневыми точками:
- `disser/` — устаревшая структура (FastAPI + старый app/)
- `disser/backend/` — актуальная структура (Flask → FastAPI migration)

**Критическая проблема:** Дублирование кода, несогласованность архитектуры.

### Технологический стек

**Backend:**
- ✅ Python 3.11
- ✅ FastAPI (после миграции из Flask)
- ✅ NumPy 1.24.3, SciPy 1.11.3
- ✅ Pydantic 2.5.0
- ⚠️ Loguru (добавлен недавно)

**Frontend:**
- ✅ React 18.2.0
- ✅ TypeScript 5.2.2
- ✅ Vite 5.1.0
- ✅ Zustand 4.5.0
- ✅ Axios для API

**Проблемы:**
- ❌ Два requirements.txt (`disser/requirements.txt` и `disser/backend/requirements.txt`)
- ❌ Нет pytest в production окружении
- ❌ Нет единой точки запуска

---

## 2. Найденные проблемы

### 🟥 Критические (блокируют запуск)

#### 2.1. Дублирование backend структуры

**Файлы:**
- `disser/main.py` (FastAPI, 50 строк)
- `disser/backend/main.py` (FastAPI, 33 строки)
- `disser/backend/core/main.py` (Flask, 112 строк) — УСТАРЕЛ
- `disser/run_backend.py` (Flask wrapper)

**Проблема:** Три точки входа, неясно какую использовать.

**Импорты:**
```python
# disser/main.py
from api.finance_routes import router as finance_router

# disser/backend/api/routes_finance.py  
from core.finance_engine import run_financial_model

# НО существует также:
# disser/backend/modules/finance/engine.py (новая версия)
```

**Решение:** Унифицировать на один `backend/main.py`.

---

#### 2.2. Несогласованные API endpoints

**Backend пути:**
- Flask routes: `/api/finance/calc` → `backend/api/routes_finance.py`
- FastAPI routes: `/finance/calc` → `api/finance_routes.py`
- FastAPI v2: `/api/finance/calc` → `backend/main.py`

**Frontend конфигурация:**
```typescript
// frontend/src/services/api.ts
baseURL: "http://127.0.0.1:5175/api"  // Порт 5175!

// frontend/src/api/client.ts
baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api"
```

**Проблема:** Frontend обращается на порт 5175, backend слушает 8000/5003.

**Решение:** Единый порт и baseURL через .env.

---

#### 2.3. Отсутствие .env файлов

**Найдено:**
- ❌ Нет `.env` в корне проекта
- ❌ Нет `frontend/.env`
- ❌ Нет `.env.example`

**Переменные используются:**
- `VITE_API_BASE_URL` (frontend)
- `HOST`, `PORT`, `DEBUG` (backend config)
- `CORS_ORIGINS`

**Решение:** Создать `.env` файлы для всех окружений.

---

### 🟧 Важные (неверные расчёты)

#### 2.4. Расхождение финансовых моделей

**Модули:**
1. `disser/backend/core/finance_engine.py` (472 строки, TEP integration)
2. `disser/backend/modules/finance/engine.py` (478 строк, calibrated)
3. `disser/app/finance/engine.py` — **УДАЛЁН** ✅

**Проблема:** Модули 1 и 2 имеют разную логику:
- `core/finance_engine.py`: ТЭП нормативы, оптимизация дельт
- `modules/finance/engine.py`: Калибровка по Excel, financing

**Документация:**
- `backend/docs/CALCULATION_PIPELINE_FULL.md` описывает модуль 1
- Тесты используют модуль 2

**Решение:** Выбрать один движок как основной, второй удалить или обозначить как legacy.

---

#### 2.5. Импорты указывают на несуществующие модули

**Grep результаты:**
```python
# disser/backend/modules/finance/validator.py:211
from .engine import run_full_model  # ✅ Существует

# disser/backend/modules/finance/optimizer.py:5
from .engine import run_financial_model  # ❌ Функция не экспортирована
```

**Проблема:** `run_financial_model()` определена в `backend/core/finance_engine.py`, но импортируется из `modules/finance/engine.py`.

**Решение:** Синхронизировать экспорты в `__init__.py`.

---

#### 2.6. Тесты не запускаются

**Статус:**
- ❌ `pytest` не установлен
- ❌ `backend/tests/` содержит 33 файла, но не выполнялись
- ✅ `app/tests/test_finance.py` существует

**Команды в отчётах:**
```bash
python -m pytest backend/tests/test_optimizer.py
# ModuleNotFoundError: No module named 'pytest'
```

**Решение:** Добавить pytest в requirements.txt и установить.

---

### 🟨 Второстепенные (структура, логи)

#### 2.7. Логирование не унифицировано

**Найдено:**
- `backend/core/logger.py` (loguru) — создан недавно
- `print()` statements в `engine.py` (строки 109, 121, 161)
- Файлы логов: `backend/backend.log`, `disser/backend.log`, `backend/server.log`

**Решение:** Заменить все `print()` на `logger`, централизовать логи.

---

#### 2.8. Устаревшие файлы не удалены

**Legacy файлы:**
- `disser/backend/core/main.py` (Flask) — после миграции на FastAPI
- `disser/run_backend.py` (обёртка для Flask)
- `disser/start.sh` (запускает `main.py` вместо `backend/main.py`)

**Решение:** Удалить или переместить в `legacy/`.

---

#### 2.9. Документация устарела

**Найдено:**
- `PROJECT-STATUS.md` — дата 2024-12-19, статус "v2.0 ГОТОВА"
- `CURRENT_STATUS.md` — дата 2025-11-13, порт 5175
- `README.md` — отсутствует в корне

**Проблема:** Статус-файлы противоречат друг другу.

**Решение:** Создать единый README.md с актуальной информацией.

---

## 3. Рекомендации

### Архитектурные решения

**A1. Единая точка входа backend**
- Оставить: `disser/backend/main.py` (FastAPI)
- Удалить: `disser/main.py`, `disser/backend/core/main.py` (Flask)
- Скрипт запуска: `disser/run_backend.py` → импорт из `backend.main`

**A2. Единый финансовый движок**
- Основной: `backend/modules/finance/engine.py` (calibrated)
- Legacy: `backend/core/finance_engine.py` → переместить в `backend/legacy/`
- Обновить все импорты на `backend.modules.finance.engine`

**A3. Централизованная конфигурация**
- Создать `.env.example` с переменными
- `VITE_API_BASE_URL=http://localhost:8000/api`
- `BACKEND_HOST=0.0.0.0`
- `BACKEND_PORT=8000`
- `LOG_LEVEL=INFO`

**A4. Структура проекта**
```
disser/
├── backend/                 # Backend FastAPI
│   ├── main.py             # Единая точка входа
│   ├── api/                # Роуты
│   ├── modules/            # Бизнес-логика
│   │   ├── finance/       # Финансы (основной движок)
│   │   └── optimizer/     # Оптимизация
│   ├── core/              # Утилиты (config, logger, norms)
│   ├── tests/             # Тесты
│   └── requirements.txt
├── frontend/               # React + Vite
│   ├── src/
│   ├── .env.development
│   └── package.json
├── .env.example
├── run_backend.py          # Запуск backend
├── start.sh                # Запуск всего проекта
└── README.md
```

---

## 4. Список задач для Исполнителя

### 🟥 Критические задачи

#### Задача 1: Унификация точки входа backend

**Файл:** `disser/backend/main.py`, `disser/run_backend.py`

**Проблема:** Три файла `main.py`, неясно какой использовать.

**Решение:**
1. Оставить `disser/backend/main.py` как основной
2. Удалить `disser/main.py`
3. Удалить `disser/backend/core/main.py` (Flask)
4. Обновить `run_backend.py`:
   ```python
   from backend.main import app
   if __name__ == "__main__":
       import uvicorn
       uvicorn.run(app, host="0.0.0.0", port=8000)
   ```

**Критерий приёмки:** `python run_backend.py` запускает FastAPI на порту 8000.

---

#### Задача 2: Создать .env файлы

**Файл:** `.env.example`, `frontend/.env.development`

**Проблема:** Отсутствуют конфигурационные файлы.

**Решение:**
1. Создать `.env.example`:
   ```env
   # Backend
   BACKEND_HOST=0.0.0.0
   BACKEND_PORT=8000
   DEBUG=false
   LOG_LEVEL=INFO
   CORS_ORIGINS=http://localhost:5173
   
   # Database (если будет)
   # DATABASE_URL=postgresql://...
   ```

2. Создать `frontend/.env.development`:
   ```env
   VITE_API_BASE_URL=http://localhost:8000/api
   ```

3. Обновить `backend/core/config.py` для чтения из .env
4. Обновить `frontend/src/services/api.ts` (уже использует VITE_API_BASE_URL ✅)

**Критерий приёмки:** Backend читает порт из .env, frontend подключается к правильному URL.

---

#### Задача 3: Синхронизация API endpoints

**Файл:** `disser/backend/api/routes_finance.py`, `disser/api/finance_routes.py`

**Проблема:** Два набора роутов с разными путями.

**Решение:**
1. Удалить `disser/api/` (старые роуты)
2. Использовать только `backend/api/routes_*.py`
3. Убедиться что все роуты регистрируются с префиксом `/api`
4. Проверить маппинг:
   - `POST /api/finance/calc` → `backend.api.routes_finance`
   - `POST /api/finance/optimize` → `backend.api.routes_finance`
   - `GET /api/health` → `backend.main`

**Критерий приёмки:** `curl http://localhost:8000/api/health` возвращает `{"status": "ok"}`.

---

#### Задача 4: Установить pytest и запустить тесты

**Файл:** `disser/backend/requirements.txt`

**Проблема:** Тесты не могут запуститься.

**Решение:**
1. Добавить в `backend/requirements.txt`:
   ```
   pytest>=7.4.3
   pytest-asyncio>=0.21.1
   httpx>=0.25.2  # для TestClient
   ```
2. Установить: `pip install -r backend/requirements.txt`
3. Запустить: `python -m pytest backend/tests/`
4. Исправить падающие тесты

**Критерий приёмки:** Все тесты проходят или помечены как xfail с комментарием.

---

### 🟧 Важные задачи

#### Задача 5: Выбрать основной финансовый движок

**Файл:** `backend/modules/finance/engine.py`, `backend/core/finance_engine.py`

**Проблема:** Два движка с разной логикой.

**Решение:**
1. Проанализировать оба:
   - `modules/finance/engine.py` — калибровка по Excel, financing
   - `core/finance_engine.py` — ТЭП нормативы, оптимизация
2. Выбрать один как основной (рекомендация: `modules/finance/engine.py`)
3. Второй переместить в `backend/legacy/finance_engine_tep.py`
4. Обновить все импорты:
   ```python
   # Вместо:
   from backend.core.finance_engine import run_financial_model
   # Использовать:
   from backend.modules.finance.engine import run_full_model
   ```
5. Создать алиасы в `backend/modules/finance/__init__.py`

**Критерий приёмки:** Все тесты используют один движок, нет конфликтов импортов.

---

#### Задача 6: Синхронизировать экспорты модулей

**Файл:** `backend/modules/finance/__init__.py`

**Проблема:** Импорты указывают на несуществующие функции.

**Решение:**
1. Проверить все импорты в `backend/modules/finance/`:
   - `optimizer.py` импортирует `run_financial_model`
   - `validator.py` импортирует `run_full_model`
2. Унифицировать названия или создать алиасы:
   ```python
   # backend/modules/finance/__init__.py
   from .engine import run_full_model
   run_financial_model = run_full_model  # алиас для совместимости
   
   __all__ = ["run_full_model", "run_financial_model", "load_input_data", "export_model"]
   ```

**Критерий приёмки:** `from backend.modules.finance import run_financial_model` работает.

---

#### Задача 7: Заменить print на logger

**Файл:** `backend/modules/optimizer/social_effect.py`, `backend/modules/optimizer/constraints.py`

**Проблема:** Debug print в production коде.

**Решение:**
1. Импортировать logger:
   ```python
   from backend.core.logger import get_logger
   logger = get_logger(__name__)
   ```
2. Заменить:
   ```python
   # Вместо:
   print(f"DEBUG: social_effect error: {e}")
   # Использовать:
   logger.error("Social effect calculation failed", exc_info=True)
   ```
3. Удалить все `print()` в `backend/modules/optimizer/`

**Критерий приёмки:** `grep -r "print(" backend/modules/` не находит debug принты.

---

### 🟨 Второстепенные задачи

#### Задача 8: Удалить legacy файлы

**Файл:** `disser/backend/core/main.py`, `disser/run_backend.py` (старая версия)

**Проблема:** Устаревшие файлы запутывают структуру.

**Решение:**
1. Создать `backend/legacy/` директорию
2. Переместить:
   - `backend/core/main.py` (Flask) → `backend/legacy/flask_main.py`
   - `backend/core/finance_engine.py` → `backend/legacy/finance_engine_tep.py`
3. Добавить README в `backend/legacy/` с объяснением

**Критерий приёмки:** Основной код не содержит устаревших файлов.

---

#### Задача 9: Создать README.md

**Файл:** `README.md` (корень проекта)

**Проблема:** Нет единого описания проекта.

**Решение:**
Создать README со структурой:
```markdown
# Система КРТ — Комплексное Развитие Территорий

## Быстрый старт

### Backend
python run_backend.py
# Сервер на http://localhost:8000

### Frontend
cd frontend
npm install
npm run dev
# Приложение на http://localhost:5173

### Полный стек
bash start.sh

## Архитектура
- Backend: FastAPI + NumPy + SciPy
- Frontend: React + TypeScript + Vite
- Финансовая модель: backend/modules/finance/
- Оптимизация: backend/modules/optimizer/

## API
- POST /api/finance/calc - Расчёт проекта
- POST /api/finance/optimize - Оптимизация
- GET /api/health - Проверка здоровья

## Тесты
pytest backend/tests/

## Документация
- API: backend/docs/api-contracts.md
- Оптимизация: backend/docs/OPTIMIZATION_ALGORITHM.md
```

**Критерий приёмки:** README содержит инструкции запуска и архитектуру.

---

#### Задача 10: Централизовать логи

**Файл:** `backend/core/logger.py`

**Проблема:** Логи в разных файлах (`backend.log`, `server.log`).

**Решение:**
1. Обновить `backend/core/logger.py`:
   ```python
   from loguru import logger
   import sys
   
   logger.remove()
   logger.add(sys.stderr, level="INFO")
   logger.add("logs/backend_{time:YYYY-MM-DD}.log", rotation="1 day", retention="30 days")
   ```
2. Удалить старые логи
3. Добавить `logs/` в `.gitignore`

**Критерий приёмки:** Все логи пишутся в `logs/backend_YYYY-MM-DD.log`.

---

## 5. Чек-лист готовности

После выполнения задач проверить:

- [ ] `python run_backend.py` запускает backend на порту 8000
- [ ] `curl http://localhost:8000/api/health` возвращает OK
- [ ] `cd frontend && npm run dev` запускает frontend на 5173
- [ ] Frontend успешно вызывает `/api/finance/calc`
- [ ] `pytest backend/tests/` все тесты проходят
- [ ] Нет дублирующих файлов `main.py`
- [ ] Нет print() в production коде
- [ ] `.env` файлы созданы и используются
- [ ] README.md содержит инструкции запуска
- [ ] Логи централизованы в `logs/`

---

## 6. Итоговая оценка

| Компонент | Статус | Проблемы |
|-----------|--------|----------|
| **Backend структура** | 🟧 60% | Дублирование, несколько точек входа |
| **Frontend** | ✅ 90% | Работает, но неправильный baseURL |
| **API интеграция** | 🟥 40% | Рассинхрон endpoints и портов |
| **Финансовая модель** | 🟧 70% | Два движка, нет ясности какой использовать |
| **Тесты** | 🟥 30% | Не запускаются (нет pytest) |
| **Документация** | 🟨 50% | Устаревшие статусы, нет README |
| **Deployment** | 🟨 60% | Файлы есть, но не проверены |

**Общая готовность к запуску: 55%**

**Блокеры:**
1. ❌ Отсутствие .env файлов
2. ❌ Несогласованность портов (frontend → 5175, backend → 8000)
3. ❌ Pytest не установлен
4. ⚠️ Дублирование backend структуры

**Время на исправление:** 4-6 часов чистой работы.

---

## 7. Приоритетная последовательность выполнения

### Этап 1: Запуск (1-2 часа)
- Задача 2: Создать .env файлы
- Задача 1: Унификация точки входа
- Задача 3: Синхронизация API
- Проверить: frontend → backend связь работает

### Этап 2: Тестирование (1 час)
- Задача 4: Установить pytest
- Запустить тесты
- Исправить критические падения

### Этап 3: Рефакторинг (2 часа)
- Задача 5: Выбрать основной движок
- Задача 6: Синхронизировать импорты
- Задача 7: Заменить print на logger

### Этап 4: Очистка (1 час)
- Задача 8: Удалить legacy
- Задача 9: Создать README
- Задача 10: Централизовать логи

---

**Статус аудита:** ✅ ЗАВЕРШЁН  
**Готовность к передаче Исполнителю:** ✅ ДА  
**Файл для Исполнителя:** `agents/executor/TASKS/task_001_boot.md`

---

**ПЛАН ГОТОВ. Скопируй в Coder Agent.**
