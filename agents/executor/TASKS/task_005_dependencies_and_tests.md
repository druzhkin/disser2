# Task 005 — Зависимости и тестовое окружение

## 🎯 Цель
Настроить тестовое окружение, установить зависимости и запустить проверку работоспособности системы.

---

## 📋 Анализ текущей ситуации

### Проблемы из отчётов Исполнителя

**Report arch_boot (2025-11-18):**
- ❌ Тесты не выполнены: `ModuleNotFoundError: No module named 'pytest'`
- ⚠️ Backend работает, но не протестирован

**Report engine_refactoring (2025-11-18):**
- ❌ Тесты не выполнены: отсутствует pytest
- ⚠️ mypy не настроен

### Зависимости

**Корневые requirements.txt:**
```
disser/requirements.txt - FastAPI minimal
disser/backend/requirements.txt - FastAPI + pytest (?)
```

**Проблема:** Нет единого source of truth для зависимостей.

---

## 🔍 Задачи

### Задача 5.1: Консолидация зависимостей

**Файл:** `disser/requirements.txt`

**Проблема:** Два файла requirements с разными зависимостями.

**Решение:**
1. Объединить все зависимости в `disser/requirements.txt`
2. Добавить секции:
   ```
   # Core backend
   fastapi>=0.104.1
   uvicorn[standard]>=0.24.0
   pydantic>=2.5.3
   numpy>=1.24.3
   scipy>=1.11.4
   
   # Logging
   loguru>=0.7.2
   
   # File handling
   python-multipart>=0.0.6
   openpyxl>=3.1.2
   
   # Testing
   pytest>=7.4.3
   pytest-asyncio>=0.21.1
   pytest-cov>=4.1.0
   httpx>=0.25.2
   
   # Type checking
   mypy>=1.7.0
   types-requests>=2.31.0
   
   # Development
   black>=23.12.0
   ruff>=0.1.8
   ```

3. Удалить `backend/requirements.txt`
4. Создать `requirements-dev.txt` для dev-окружения

**Критерий приёмки:** 
```bash
pip install -r requirements.txt
python -c "import pytest; import mypy; print('OK')"
```

---

### Задача 5.2: Установка зависимостей

**Файл:** Виртуальное окружение

**Проблема:** Зависимости не установлены в текущем окружении.

**Решение:**
1. Создать виртуальное окружение:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

2. Установить зависимости:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Проверить установку:
   ```bash
   pip list | grep -E "pytest|fastapi|numpy|scipy"
   ```

**Критерий приёмки:** Все пакеты из requirements.txt установлены.

---

### Задача 5.3: Конфигурация pytest

**Файл:** `pytest.ini` или `pyproject.toml`

**Проблема:** Нет конфигурации pytest.

**Решение:**
Создать `pytest.ini`:
```ini
[pytest]
testpaths = backend/tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
    --cov=backend
    --cov-report=term-missing
    --cov-report=html

markers =
    unit: Unit tests
    integration: Integration tests
    api: API tests
    slow: Slow tests

asyncio_mode = auto
```

**Критерий приёмки:** `pytest --collect-only` показывает список тестов.

---

### Задача 5.4: Запуск базовых тестов

**Файл:** `backend/tests/`

**Проблема:** Тесты не запускались с момента рефакторинга.

**Решение:**
1. Запустить все тесты:
   ```bash
   python -m pytest backend/tests/ -v
   ```

2. Если есть падения, зафиксировать:
   - Список упавших тестов
   - Трассировки ошибок
   - Причины (import error, assertion, etc)

3. Пометить известные проблемы:
   ```python
   @pytest.mark.xfail(reason="Ожидается рефакторинг после миграции")
   def test_old_api():
       ...
   ```

4. Создать отчёт: `backend/tests/TEST_RESULTS.md`

**Критерий приёмки:** Pytest выполняется без `ModuleNotFoundError`.

---

### Задача 5.5: Настройка mypy

**Файл:** `mypy.ini` или `pyproject.toml`

**Проблема:** Проверка типов не настроена.

**Решение:**
Создать `mypy.ini`:
```ini
[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = False
check_untyped_defs = True
ignore_missing_imports = True

[mypy-backend.modules.finance.*]
ignore_errors = False

[mypy-backend.modules.optimizer.*]
ignore_errors = False

[mypy-tests.*]
ignore_errors = True
```

Запустить проверку:
```bash
mypy backend/modules/finance/
mypy backend/modules/optimizer/
```

**Критерий приёмки:** mypy запускается и показывает найденные проблемы (не обязательно 0 ошибок).

---

### Задача 5.6: Smoke test системы

**Файл:** `backend/tests/test_smoke.py`

**Проблема:** Нет быстрой проверки работоспособности.

**Решение:**
Создать smoke test:
```python
"""Smoke tests — быстрая проверка критических компонентов."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    """Проверка /health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_health_endpoint():
    """Проверка /api/health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200


def test_finance_calc_endpoint_exists():
    """Проверка что endpoint /api/finance/calc существует."""
    # Отправляем пустой запрос, ожидаем 422 (validation error), а не 404
    response = client.post("/api/finance/calc", json={})
    assert response.status_code != 404, "Endpoint не найден"


def test_import_finance_engine():
    """Проверка импорта финансового движка."""
    try:
        from backend.modules.finance.engine import run_full_model
        assert callable(run_full_model)
    except ImportError as e:
        pytest.fail(f"Не удалось импортировать финансовый движок: {e}")


def test_import_optimizer():
    """Проверка импорта оптимизатора."""
    try:
        from backend.modules.optimizer.optimizer import ProjectOptimizer
        assert ProjectOptimizer is not None
    except ImportError as e:
        pytest.fail(f"Не удалось импортировать оптимизатор: {e}")


@pytest.mark.skip(reason="Требуется тестовый JSON")
def test_finance_calc_basic():
    """Базовый тест расчёта финансовой модели."""
    payload = {
        "project": {
            "name": "Smoke Test",
            "site_area_ha": 10.0,
            "far": 2.0,
            "structure": {"res": 0.7, "com": 0.2, "soc": 0.1},
            "sellable_coef": {"res": 0.85, "com": 0.9},
            "duration_q": 18
        },
        "economics": {
            "price_per_m2": {"res": 250000, "com": 300000},
            "cost_per_m2": 120000,
            "infra_cost_per_m2": 15000,
            "discount_rate_annual": 0.20
        },
        "schedule": {
            "capex_distribution": [0.1] * 10 + [0.0] * 8,
            "revenue_distribution": [0.0] * 10 + [0.125] * 8
        }
    }
    
    response = client.post("/api/finance/calc", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "kpi" in data
    assert "npv" in data["kpi"]
```

Запустить:
```bash
pytest backend/tests/test_smoke.py -v
```

**Критерий приёмки:** Как минимум 5/6 тестов проходят (последний может быть пропущен).

---

### Задача 5.7: CI конфигурация (опционально)

**Файл:** `.github/workflows/tests.yml`

**Проблема:** Нет автоматического запуска тестов.

**Решение:**
Создать GitHub Actions workflow:
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run smoke tests
      run: |
        pytest backend/tests/test_smoke.py -v
    
    - name: Run all tests
      run: |
        pytest backend/tests/ -v --cov=backend
```

**Критерий приёмки:** Workflow запускается при push.

---

## 📊 Приоритет выполнения

1. **Задача 5.1** — Консолидация requirements.txt (15 мин)
2. **Задача 5.2** — Установка зависимостей (10 мин)
3. **Задача 5.3** — Конфигурация pytest (10 мин)
4. **Задача 5.6** — Smoke test (30 мин)
5. **Задача 5.4** — Запуск всех тестов (1 час)
6. **Задача 5.5** — Настройка mypy (20 мин)
7. **Задача 5.7** — CI конфигурация (опционально, 30 мин)

**Общее время:** 2-3 часа

---

## ✅ Критерии готовности

После выполнения задач проверить:

- [ ] `pip list | grep pytest` показывает установленный pytest
- [ ] `pytest --version` возвращает версию
- [ ] `pytest --collect-only` находит тесты в `backend/tests/`
- [ ] `pytest backend/tests/test_smoke.py` проходит 5+ тестов
- [ ] `mypy backend/modules/finance/` запускается без ошибок импорта
- [ ] Создан файл `backend/tests/TEST_RESULTS.md` с результатами
- [ ] requirements.txt содержит pytest, mypy, httpx

---

## 📤 Output

После выполнения отчёт сохранить в:
`agents/executor/REPORTS/report_20251118_dependencies_tests.md`

Отчёт должен содержать:
- Список установленных пакетов (`pip list`)
- Результаты pytest (`pytest --tb=short`)
- Результаты mypy
- Список падающих тестов (если есть)
- Рекомендации по исправлению

---

**ПЛАН ГОТОВ. Скопируй в Coder Agent.**

