# Task 009 — Исправить import errors в тестах

**Приоритет:** 🔴 P0  
**Спринт:** 1  
**Оценка:** 3 SP (6 часов)  
**Статус:** ⏳ Ожидает выполнения

---

## Проблема

19 тестов используют относительные импорты (`from modules.*`), которые не работают в pytest:

```python
# ❌ НЕПРАВИЛЬНО
from modules.finance.facade import optimize_project
from modules.tep.calculator import TEP_Calculator

# ModuleNotFoundError: No module named 'modules'
```

---

## Решение

Переписать все относительные импорты на абсолютные с префиксом `backend.`.

---

## Действия

### Шаг 1: Найти все файлы с проблемными импортами

```bash
grep -r "from modules\." disser/backend/tests/
grep -r "import modules\." disser/backend/tests/
```

**Ожидаемый вывод:**
```
disser/backend/tests/test_tep_calc.py:from modules.tep.calculator import TEP_Calculator
disser/backend/tests/test_optimization_social_focus.py:from modules.finance.facade import optimize_project
...
```

### Шаг 2: Исправить каждый файл

**Правило:** Добавить префикс `backend.` ко всем импортам.

**Примеры исправлений:**

```python
# test_tep_calc.py
# БЫЛО:
from modules.tep.calculator import TEP_Calculator

# СТАЛО:
from backend.modules.tep.calculator import TEP_Calculator
```

```python
# test_optimization_social_focus.py
# БЫЛО:
from modules.finance.facade import optimize_project

# СТАЛО:
from backend.modules.finance.facade import optimize_project
```

```python
# Если импорт из api:
# БЫЛО:
from api.routes_finance import router

# СТАЛО:
from backend.api.routes_finance import router
```

### Шаг 3: Проверить каждый исправленный файл

```bash
python -m pytest disser/backend/tests/test_tep_calc.py --collect-only
python -m pytest disser/backend/tests/test_optimization_social_focus.py --collect-only
```

**Ожидаемый вывод:**
```
collected X items
```

### Шаг 4: Проверить все тесты

```bash
python -m pytest disser/backend/tests/ --collect-only 2>&1 | grep "ModuleNotFoundError"
```

**Ожидаемый вывод:** *(пусто - нет ошибок)*

---

## Список файлов для исправления

На основе типичной структуры, вероятно нужно исправить:

1. `test_tep_calc.py`
2. `test_optimization_social_focus.py`
3. `test_finmodel_excel.py` (если есть импорты из `modules`)
4. `test_map_and_ontology_api.py` (если есть импорты из `api`)
5. Другие файлы найденные через grep

**Полный список получить через:**

```bash
grep -rl "from modules\." disser/backend/tests/
```

---

## Критерии приёмки

- [ ] Все относительные импорты `from modules.*` исправлены
- [ ] Все относительные импорты `from api.*` исправлены (если есть)
- [ ] `grep -r "from modules\." disser/backend/tests/` не находит совпадений
- [ ] `pytest --collect-only` собирает все тесты без ModuleNotFoundError
- [ ] Количество собранных тестов: 71+ (было 52)

---

## Тестирование

### Тест 1: Нет относительных импортов

```bash
# Должно быть пусто:
grep -r "from modules\." disser/backend/tests/
grep -r "from api\." disser/backend/tests/
```

### Тест 2: Все тесты собираются

```bash
python -m pytest disser/backend/tests/ --collect-only
# Expected: collected 71+ items
```

### Тест 3: Нет ошибок импорта

```bash
python -m pytest disser/backend/tests/ --collect-only 2>&1 | grep -E "ModuleNotFoundError|ImportError"
# Expected: (пусто)
```

---

## Примечания

- **Не трогать** импорты из `app.finance.*` — они будут исправлены в Task 010
- **Не трогать** импорты внутри `backend/modules/` — только в `backend/tests/`
- Если файл импортирует несуществующий модуль — отметить в отчёте

---

## Возможные проблемы

### Проблема 1: Модуль не существует

```python
from backend.modules.finance.facade import optimize_project
# ModuleNotFoundError: No module named 'backend.modules.finance.facade'
```

**Решение:** Проверить что файл `backend/modules/finance/facade.py` существует. Если нет — найти правильный путь:

```bash
find disser -name "facade.py"
```

### Проблема 2: Циклический импорт

Если после исправления появляется `ImportError: cannot import name 'X' from partially initialized module`:

**Решение:** Отметить в отчёте, исправление будет в Спринте 2.

---

**Результат:** После выполнения создать отчёт `report_009_imports_fixed.md` со списком исправленных файлов.



