# Task 2025-11-18: Полный аудит проекта для миграции

## Summary

Провести полный технический аудит проекта с анализом зависимостей, импортов и реально используемых файлов. Создать детальный отчёт `PROJECT_AUDIT_REPORT.md` со списком конкретных файлов для миграции в чистый проект `disser2`.

## Analysis

### Проблема

Текущий `MIGRATION_PLAN.md` содержит анализ на уровне папок, но не на уровне файлов. Нужен детальный аудит:

1. **Граф зависимостей:** Какие модули импортируют друг друга
2. **Точки входа:** `main.py`, `run_backend.py`, frontend entry points
3. **Мёртвый код:** Неиспользуемые файлы, старые версии, дубликаты
4. **Критичные файлы:** Без которых проект не запустится
5. **Опциональные файлы:** Тесты, документация, примеры

### Текущая информация

**Backend entry point:** `disser/backend/main.py`
- 8 роутеров: ahp, core, finance, map, ontology, tep, optimizer, validation
- Импорты из `backend.api.*`, `backend.core.config`

**Frontend entry point:** `disser/frontend/src/main.tsx` (предположительно)
- React app с Vite
- Dependencies: 20+ пакетов

**Корневые скрипты:**
- `package.json` → `auto_sync.js` (агенты синхронизация)
- `requirements.txt` → Python зависимости

**Размеры:**
- Всего: 302 MB
- disser/: 267 MB (из них node_modules 205 MB)
- Чистый код: ~62 MB

## Actions

### 1. Анализ Backend зависимостей

#### 1.1. Построить граф импортов

Для каждого `.py` файла в `disser/backend/` и `disser/app/`:

1. Найти все `from backend.*` импорты
2. Найти все `from app.*` импорты
3. Найти внешние зависимости (из `requirements.txt`)
4. Построить граф: кто кого импортирует

**Результат:** Граф в формате:
```
backend/main.py →
  backend/api/routes_ahp.py →
    backend/modules/ahp/calculator.py →
      backend/models/ahp.py
      numpy
    backend/modules/ontology/neo4j_loader.py →
      backend/core/ontology_config.py
      neo4j
```

#### 1.2. Найти точки входа

- `disser/backend/main.py` — основной entry point
- `disser/run_backend.py` (если есть) — wrapper для запуска
- Скрипты в `disser/backend/scripts/` (если есть)

#### 1.3. Найти неиспользуемые файлы

Файлы которые:
- Не импортируются никем
- Не являются точками входа
- Не используются в конфигах

**Исключения:** Тесты могут импортировать модули напрямую

### 2. Анализ Frontend зависимостей

#### 2.1. Найти entry point

- `disser/frontend/src/main.tsx` или `disser/frontend/src/index.tsx`
- `disser/frontend/index.html` с `<script>` тегом

#### 2.2. Проанализировать импорты

Для каждого `.tsx`, `.ts` файла:
- Найти все `import` из локальных модулей
- Найти импорты из `node_modules` (проверить что в `package.json`)
- Построить граф зависимостей

#### 2.3. Найти неиспользуемые компоненты

- Компоненты не импортируемые ни одним файлом
- Страницы не зарегистрированные в роутере
- Утилиты не используемые нигде

### 3. Анализ конфигов и скриптов

#### 3.1. Критичные конфиги (ОБЯЗАТЕЛЬНЫ)

Проверить наличие и содержимое:
- `requirements.txt` — Python зависимости ✅
- `disser/frontend/package.json` — npm зависимости ✅
- `package.json` (корень) — агенты ✅
- `pytest.ini` — pytest конфиг
- `mypy.ini` — mypy конфиг
- `.cursorrules` — правила Cursor
- `.gitignore` — Git exclusions

#### 3.2. Скрипты запуска

Найти все скрипты для запуска проекта:
- `*.sh` — bash скрипты
- `*.bat`, `*.ps1` — Windows скрипты
- `docker-compose.yml` — Docker setup
- `Dockerfile` — Docker build

Определить какие РЕАЛЬНО используются (проверить в документации).

#### 3.3. Env файлы

- `.env`, `.env.example` — environment variables
- `.env.local`, `.env.production` — env для разных окружений

### 4. Анализ данных и ресурсов

#### 4.1. Папка `disser/data/`

Содержимое:
- Реальные данные проекта → копировать
- Временные файлы → не копировать
- Примеры данных → опционально

#### 4.2. Папка `disser/backend/data/`

Содержимое:
- JSON файлы с данными
- Тестовые данные
- Референсные данные

#### 4.3. Uploads и кеши

- `disser/data/uploads/` — загруженные пользователями файлы
- `disser/backend/tmp/` — временные файлы
- `disser/backend/logs/` — логи (не копировать если старые)

### 5. Анализ тестов

#### 5.1. Backend тесты

Путь: `disser/backend/tests/`

Классификация:
- Unit тесты → копировать (нужны для разработки)
- Integration тесты → копировать
- Smoke тесты → копировать
- Performance тесты → опционально

#### 5.2. Frontend тесты

Путь: `disser/frontend/tests/`

Типы:
- Jest тесты → копировать
- Playwright E2E → копировать
- Тестовые fixtures → копировать

### 6. Создание отчёта

Создать файл `PROJECT_AUDIT_REPORT.md` со структурой:

```markdown
# ОТЧЁТ АУДИТА ПРОЕКТА

## 1. ГРАФ ЗАВИСИМОСТЕЙ BACKEND

### Entry Points:
- disser/backend/main.py (главный)
- [другие точки входа]

### Модули по категориям:

#### API Layer (routes):
- disser/backend/api/routes_ahp.py → используется main.py → КОПИРОВАТЬ
- disser/backend/api/routes_core.py → используется main.py → КОПИРОВАТЬ
[...]

#### Business Logic (modules):
- disser/backend/modules/ahp/calculator.py → используется routes_ahp.py → КОПИРОВАТЬ
[...]

#### Models (pydantic):
- disser/backend/models/ahp.py → используется calculator.py → КОПИРОВАТЬ
[...]

#### Core (config, utils):
- disser/backend/core/config.py → используется main.py → КОПИРОВАТЬ
[...]

### Неиспользуемые файлы (мёртвый код):
- disser/backend/old_calculator.py → не импортируется → НЕ КОПИРОВАТЬ
[...]

## 2. ГРАФ ЗАВИСИМОСТЕЙ FRONTEND

### Entry Point:
- disser/frontend/src/main.tsx

### Компоненты:
- src/components/Button.tsx → используется Page.tsx → КОПИРОВАТЬ
[...]

### Неиспользуемые:
- src/components/OldButton.tsx → не импортируется → НЕ КОПИРОВАТЬ
[...]

## 3. КОНФИГИ И СКРИПТЫ

### Критичные (ОБЯЗАТЕЛЬНЫ):
- requirements.txt → КОПИРОВАТЬ
- package.json (корень) → КОПИРОВАТЬ
- disser/frontend/package.json → КОПИРОВАТЬ
[...]

### Опциональные:
- docker-compose.yml → КОПИРОВАТЬ (если используется)
[...]

## 4. ДАННЫЕ

### Реальные данные:
- disser/data/reference.json → КОПИРОВАТЬ
[...]

### Временные данные:
- disser/data/uploads/temp_* → НЕ КОПИРОВАТЬ
[...]

## 5. ТЕСТЫ

### Backend:
- disser/backend/tests/test_ahp.py → КОПИРОВАТЬ
[...]

### Frontend:
- disser/frontend/tests/Button.test.tsx → КОПИРОВАТЬ
[...]

## 6. ФИНАЛЬНЫЙ СПИСОК ФАЙЛОВ

### КОПИРОВАТЬ (XXX файлов, XX MB):

```
disser/backend/main.py
disser/backend/api/routes_ahp.py
disser/backend/api/routes_core.py
[...]
```

### НЕ КОПИРОВАТЬ (XXX файлов, XX MB):

```
disser/backend/old_*.py
disser/frontend/node_modules/
[...]
```

## 7. СТАТИСТИКА

| Категория | Всего файлов | Копировать | Не копировать |
|-----------|--------------|------------|---------------|
| Backend .py | XXX | XXX | XXX |
| Frontend .tsx/.ts | XXX | XXX | XXX |
| Конфиги | XXX | XXX | XXX |
| Тесты | XXX | XXX | XXX |
| Данные | XXX | XXX | XXX |
| **ИТОГО** | **XXX** | **XXX** | **XXX** |

| Категория | Размер всего | Копировать | Экономия |
|-----------|--------------|------------|----------|
| Backend | XX MB | XX MB | XX MB |
| Frontend | XX MB | XX MB | XX MB |
| **ИТОГО** | **302 MB** | **~XX MB** | **~XX MB** |
```

## Output

Исполнитель должен сохранить отчёт в:
`PROJECT_AUDIT_REPORT.md` (корень проекта)

**В отчёте должны быть:**

1. ✅ Полный граф импортов backend
2. ✅ Полный граф импортов frontend
3. ✅ Список всех точек входа
4. ✅ Список мёртвого кода (неиспользуемые файлы)
5. ✅ Классификация всех конфигов
6. ✅ Анализ данных и ресурсов
7. ✅ Финальный список: что копировать / что не копировать
8. ✅ Статистика по файлам и размерам

---

## Constraints

- **Анализ импортов:** Использовать `ast` модуль Python для парсинга импортов
- **Граф зависимостей:** Можно использовать библиотеки (`pipdeptree`, `modulefinder`)
- **Frontend анализ:** Парсинг `import` из `.ts/.tsx` (regex или ast-подобный парсер)
- **Не запускать код:** Только статический анализ
- **Время:** ~30-40 минут на полный аудит

---

## Tools для анализа

### Python импорты:

```python
import ast
import os

def analyze_imports(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        tree = ast.parse(f.read())
    
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    
    return imports
```

### TypeScript/JavaScript импорты:

```python
import re

def analyze_ts_imports(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Регулярка для import statements
    pattern = r'import\s+.*?\s+from\s+["\'](.+?)["\']'
    imports = re.findall(pattern, content)
    
    return imports
```

### Поиск мёртвого кода:

```python
def find_dead_code(all_files, import_graph):
    entry_points = ['main.py', 'run_backend.py']
    reachable = set()
    
    # BFS от entry points
    queue = entry_points.copy()
    while queue:
        current = queue.pop(0)
        if current in reachable:
            continue
        reachable.add(current)
        queue.extend(import_graph.get(current, []))
    
    # Файлы не достижимые от entry points
    dead_files = set(all_files) - reachable
    return dead_files
```

---

## Acceptance Criteria

- [ ] `PROJECT_AUDIT_REPORT.md` создан в корне проекта
- [ ] Полный граф импортов backend построен
- [ ] Полный граф импортов frontend построен
- [ ] Найдены все entry points (main.py, main.tsx, и т.д.)
- [ ] Найден весь мёртвый код (неиспользуемые файлы)
- [ ] Все конфиги классифицированы (критичные / опциональные)
- [ ] Проанализированы данные (реальные / временные)
- [ ] Финальный список: КОПИРОВАТЬ vs НЕ КОПИРОВАТЬ
- [ ] Статистика: количество файлов и размеры
- [ ] Отчёт детальный (не на уровне папок, на уровне файлов)

**Deadline:** 2025-11-18 (сегодня, 1-2 часа работы)

---

## Dependencies

**Блокируется задачами:** Нет (первая задача цепочки миграции)

**Блокирует задачи:**
- Создание скрипта миграции `migrate_project.ps1`
- Финализация `MIGRATION_PLAN.md`

---

## Expected Outcome

После выполнения будет:
1. ✅ Понятно какие КОНКРЕТНО файлы копировать (список)
2. ✅ Понятно какой мёртвый код не копировать
3. ✅ Граф зависимостей для отладки если что-то сломается
4. ✅ Точный размер нового проекта (прогноз)

**Затем:**
- Архитектор финализирует `MIGRATION_PLAN.md` с конкретными файлами
- Исполнитель создаст `migrate_project.ps1` со списком файлов
- Пользователь запустит миграцию с уверенностью что всё правильно

---

**Приоритет:** P0 (критический — блокирует миграцию)

**Сложность:** High (1-2 часа детального анализа)
