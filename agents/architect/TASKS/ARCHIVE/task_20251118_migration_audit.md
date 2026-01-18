# Task 2025-11-18: Полный аудит проекта для миграции

## Summary

Провести глубокий аудит всех файлов проекта для определения ТОЧНОГО списка рабочих файлов. Проанализировать точки входа (entry points), построить граф зависимостей, выявить мёртвый код и временные файлы. Создать детальный отчёт с обоснованием каждого файла.

## Analysis

### Проблема текущего подхода

Копирование по папкам без анализа приведёт к:
- Копированию мёртвого кода (неиспользуемые модули)
- Копированию временных файлов (test data, debug scripts)
- Копированию дубликатов (backend/ в корне и disser/backend/)
- Потере критичных файлов (если они в неожиданных местах)

### Что нужно

**Полный граф зависимостей:**
```
Entry Points → Imports → Functions → Data Files
```

**Для каждого файла определить:**
1. Используется ли он в production коде?
2. Вызывается ли из entry points?
3. Есть ли на него импорты?
4. Это тест, мок или реальный код?
5. Это конфиг или временный файл?

## Actions

### 1. Анализ Entry Points (Точки входа)

#### 1.1. Backend Entry Points

**Найти и проанализировать:**
- `disser/backend/main.py` — FastAPI app
- `run_backend.py` (если есть) — скрипт запуска
- `start.sh` / `start.bat` — запуск системы
- `docker-compose.yml` — Docker точки входа

**Для каждого entry point:**
```python
# Пример анализа main.py
Entry: disser/backend/main.py
├── imports:
│   ├── backend.api.routes_ahp → USED
│   ├── backend.api.routes_core → USED
│   ├── backend.api.routes_finance → USED
│   ├── backend.api.routes_map → USED
│   ├── backend.api.routes_ontology → USED
│   ├── backend.api.routes_tep → USED
│   ├── backend.api.routes_optimizer → USED
│   ├── backend.api.routes_validation → USED
│   └── backend.core.config → USED
└── status: ✅ PRODUCTION CODE
```

#### 1.2. Frontend Entry Points

**Найти и проанализировать:**
- `disser/frontend/src/main.tsx` — React entry
- `disser/frontend/index.html` — HTML entry
- `disser/frontend/vite.config.ts` — build config

**Построить граф импортов:**
```
main.tsx
├── App.tsx → USED
├── router → USED
├── store → USED
└── components → USED (какие именно?)
```

#### 1.3. Scripts Entry Points

**Найти все скрипты:**
- `*.py` в корне проекта
- `scripts/*.py`, `scripts/*.sh`
- `disser/scripts/*.py`

**Классифицировать:**
- Production scripts → КОПИРОВАТЬ
- Debug scripts → НЕ КОПИРОВАТЬ
- Test scripts → КОПИРОВАТЬ (если тесты нужны)
- One-time migration scripts → НЕ КОПИРОВАТЬ

### 2. Построение графа импортов Python

#### 2.1. Собрать все импорты

**Команда для анализа:**
```python
import ast
import os

def collect_imports(file_path):
    with open(file_path) as f:
        tree = ast.parse(f.read())
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append(node.module)
    return imports
```

**Создать файл `disser_imports.json`:**
```json
{
  "disser/backend/main.py": {
    "imports": ["fastapi", "backend.api.routes_ahp", ...],
    "status": "production",
    "used_by": []
  },
  "disser/backend/api/routes_ahp.py": {
    "imports": ["backend.modules.ahp.calculator", ...],
    "status": "production",
    "used_by": ["disser/backend/main.py"]
  }
}
```

#### 2.2. Выявить неиспользуемые файлы

**Критерии мёртвого кода:**
- Нет импортов из entry points
- Нет импортов из других модулей
- Не используется в тестах
- Не CLI скрипт

**Пример:**
```python
# disser/backend/old_module.py — нет импортов → DEAD CODE
# disser/backend/api/routes_ahp.py — импортируется в main.py → LIVE
```

### 3. Анализ Frontend зависимостей

#### 3.1. TypeScript/React импорты

**Построить граф:**
```bash
# Использовать grep для поиска импортов
grep -r "^import.*from" disser/frontend/src --include="*.tsx" --include="*.ts"
```

**Выявить:**
- Какие компоненты используются
- Какие страницы активны
- Какие утилиты нужны
- Какие store/state модули активны

#### 3.2. Анализ package.json зависимостей

**Проверить:**
- Используется ли каждая зависимость в коде
- Есть ли неиспользуемые пакеты (через `depcheck`)

### 4. Анализ конфигурационных файлов

#### 4.1. Python конфиги

| Файл | Используется | Действие |
|------|--------------|----------|
| `requirements.txt` | ✅ pip install | КОПИРОВАТЬ |
| `requirements-dev.txt` | ⚠️ dev only | ПРОВЕРИТЬ |
| `pytest.ini` | ✅ tests | КОПИРОВАТЬ |
| `mypy.ini` | ✅ type check | КОПИРОВАТЬ |
| `setup.py` | ❓ | ПРОВЕРИТЬ |
| `pyproject.toml` | ❓ | ПРОВЕРИТЬ |

#### 4.2. Node.js конфиги

| Файл | Используется | Действие |
|------|--------------|----------|
| `package.json` (корень) | ✅ agents sync | КОПИРОВАТЬ |
| `package.json` (frontend) | ✅ frontend build | КОПИРОВАТЬ |
| `package-lock.json` | ✅ lock versions | КОПИРОВАТЬ |
| `tsconfig.json` | ✅ TS compiler | КОПИРОВАТЬ |
| `vite.config.ts` | ✅ bundler | КОПИРОВАТЬ |
| `tailwind.config.js` | ✅ styles | КОПИРОВАТЬ |
| `postcss.config.js` | ✅ CSS | КОПИРОВАТЬ |

#### 4.3. Docker конфиги

| Файл | Используется | Действие |
|------|--------------|----------|
| `Dockerfile` | ❓ | ПРОВЕРИТЬ |
| `docker-compose.yml` | ❓ | ПРОВЕРИТЬ |
| `.dockerignore` | ⚠️ если Docker | КОПИРОВАТЬ |

### 5. Анализ data/ и uploads/

#### 5.1. Классификация файлов

**Для каждого файла в data/ определить:**
- Используется ли в коде (grep по названию файла)
- Это реальные данные или тестовые?
- Это результаты или входные данные?
- Временный файл или постоянный?

**Пример анализа:**
```
data/
├── uploads/
│   ├── test_data.xlsx → TEMP (из тестов) → НЕ КОПИРОВАТЬ
│   └── reference_data.xlsx → USED (в production) → КОПИРОВАТЬ
└── base_project.json → USED (в коде) → КОПИРОВАТЬ
```

#### 5.2. Grep по названиям файлов

```bash
# Для каждого файла в data/
grep -r "test_data.xlsx" disser/backend --include="*.py"
# Если 0 результатов → не используется
```

### 6. Анализ backend/ в корне vs disser/backend/

#### 6.1. Сравнение структур

**Задача:** Определить это дубликаты или разные модули?

**Анализ:**
```bash
# Список файлов backend/ (корень)
ls -la backend/

# Список файлов disser/backend/
ls -la disser/backend/

# Сравнение
diff -r backend/ disser/backend/ (если возможно)
```

**Критерий:**
- Если идентичны → копировать только один
- Если разные → копировать оба, разобраться в назначении
- Если корневой backend/ не импортируется → не копировать

#### 6.2. Проверка импортов

```python
# Есть ли импорты вида:
from backend.xxx import yyy  # Корневой backend
# vs
from disser.backend.xxx import yyy  # disser/backend
```

### 7. Анализ agents/

#### 7.1. Структура agents/

**Проанализировать:**
- `agents/memory/` — активна ли?
- `agents/architect/TASKS/` — нужны ли старые задачи?
- `agents/executor/REPORTS/` — нужны ли старые отчёты?
- `agents/agents.json` — используется ли?

**Критерии:**
- Если memory используется → КОПИРОВАТЬ
- Старые TASKS/REPORTS — решение пользователя (архив или копировать)
- CONFIG.json — КОПИРОВАТЬ (конфиги агентов)

### 8. Анализ тестов

#### 8.1. Какие тесты нужны?

**Классификация:**
- Unit тесты → КОПИРОВАТЬ (проверяют код)
- Integration тесты → КОПИРОВАТЬ
- E2E тесты → ПРОВЕРИТЬ (могут требовать доп. setup)
- Временные тесты → НЕ КОПИРОВАТЬ

**Файлы:**
```
disser/backend/tests/ → КОПИРОВАТЬ (если pytest.ini ссылается)
disser/frontend/tests/ → КОПИРОВАТЬ (если package.json содержит test script)
disser/tests/ → ПРОВЕРИТЬ (что это?)
```

### 9. Выявление временных/debug файлов

#### 9.1. Паттерны временных файлов

**Искать файлы:**
- `*_temp.py`, `*_old.py`, `*_backup.py`
- `debug_*.py`, `test_*.py` (вне tests/)
- `*.tmp`, `*.bak`
- Датированные файлы: `module_20241115.py`

**Пример grep:**
```bash
find disser/ -name "*_temp.*" -o -name "*_old.*" -o -name "*_backup.*"
```

#### 9.2. Анализ логов

**Проверить:**
```bash
# Размер логов
du -sh disser/logs/ disser/backend/logs/

# Содержимое
ls -lh disser/logs/

# Решение: Логи НЕ копировать (восстановятся при работе)
```

### 10. Создание финального списка файлов

#### 10.1. Структура отчёта

**Создать файл `MIGRATION_AUDIT_REPORT.md`:**

```markdown
## ФАЙЛЫ ДЛЯ КОПИРОВАНИЯ

### Backend (Python)
- ✅ disser/backend/main.py - entry point
- ✅ disser/backend/api/*.py - все API routes (8 файлов)
- ✅ disser/backend/modules/ahp/*.py - AHP модуль (используется)
- ✅ disser/backend/modules/finance/*.py - Finance модуль
- ✅ disser/backend/modules/ontology/*.py - Ontology модуль
- ✅ disser/backend/core/*.py - core utils
- ✅ disser/backend/models/*.py - Pydantic models
- ❌ disser/backend/old_module.py - не импортируется (DEAD CODE)

### Frontend (React)
- ✅ disser/frontend/src/main.tsx - entry point
- ✅ disser/frontend/src/App.tsx - root component
- ✅ disser/frontend/src/pages/*.tsx - все страницы
- ✅ disser/frontend/src/components/*.tsx - используемые компоненты
- ❌ disser/frontend/src/components/OldButton.tsx - не импортируется

### Конфиги
- ✅ requirements.txt
- ✅ package.json (x2)
- ✅ pytest.ini, mypy.ini
- ✅ tsconfig.json, vite.config.ts
- ✅ .gitignore, .cursorrules

### Data
- ✅ disser/data/base_project.json - используется в коде
- ❌ disser/data/uploads/test_*.xlsx - временные файлы

### Scripts
- ✅ start.sh - production script
- ❌ debug_check.ps1 - debug script

### Agents
- ✅ agents/memory/ - используется
- ✅ agents/architect/CONFIG.json
- ⚠️ agents/architect/TASKS/ - решение пользователя
- ⚠️ agents/executor/REPORTS/ - решение пользователя

## ФАЙЛЫ НЕ ДЛЯ КОПИРОВАНИЯ

### Мёртвый код
- ❌ disser/backend/old_module.py - нет импортов
- ❌ disser/frontend/src/components/Unused.tsx - не импортируется

### Временные файлы
- ❌ disser/data/uploads/temp_*.xlsx
- ❌ disser/backend/test_manual.py

### Кеши и логи
- ❌ .mypy_cache/ - 33 MB
- ❌ __pycache__/ - везде
- ❌ logs/ - восстановятся

### node_modules
- ❌ node_modules/ - 205 MB (npm install восстановит)

## СТАТИСТИКА

Всего файлов: 1500+
Копируем: ~600
Не копируем: ~900
Экономия: 60%
```

## Output

Исполнитель должен сохранить отчёт в:
`MIGRATION_AUDIT_REPORT.md` (корень проекта)

**В отчёте должны быть:**

1. ✅ Полный список файлов для копирования с обоснованием
2. ✅ Полный список файлов НЕ для копирования с причиной
3. ✅ Граф зависимостей для entry points
4. ✅ Статистика по категориям файлов
5. ✅ Список мёртвого кода
6. ✅ Список временных файлов
7. ✅ Рекомендации по спорным файлам
8. ✅ Финальный размер после миграции

## Constraints

- **Анализ всех .py файлов:** Построить import graph
- **Анализ всех .tsx/.ts файлов:** Построить import graph
- **Проверка использования data files:** Grep по названиям
- **Классификация scripts:** Production vs Debug
- **Выявление дубликатов:** backend/ vs disser/backend/
- **No assumptions:** Каждый файл обосновать
- **Evidence-based:** Каждое решение подтвердить фактами (grep results, import analysis)

## Tools

### Для Python анализа:
```python
import ast
import os
from pathlib import Path

def analyze_imports(root_dir):
    """Собрать все импорты из .py файлов"""
    pass
```

### Для TypeScript анализа:
```bash
# Grep импортов
grep -r "^import.*from" --include="*.tsx" --include="*.ts"
```

### Для поиска неиспользуемых файлов:
```bash
# Для каждого файла проверить есть ли импорты
find . -name "*.py" -exec basename {} \; | while read file; do
    count=$(grep -r "import.*$file" . | wc -l)
    if [ $count -eq 0 ]; then
        echo "UNUSED: $file"
    fi
done
```

## Acceptance Criteria

- [ ] Построен граф зависимостей для main.py
- [ ] Построен граф зависимостей для main.tsx
- [ ] Проанализированы все скрипты (production vs debug)
- [ ] Проверены все файлы в data/ на использование
- [ ] Выявлен мёртвый код (файлы без импортов)
- [ ] Классифицированы все конфиги
- [ ] Сравнены backend/ и disser/backend/
- [ ] Проанализированы agents/ (что нужно)
- [ ] Создан отчёт MIGRATION_AUDIT_REPORT.md
- [ ] Каждое решение подтверждено фактами

**Deadline:** 2025-11-19

---

**Приоритет:** P0 (блокирует миграцию)

**Сложность:** High (6-8 часов работы)

**Результат:** Точный список файлов для копирования с обоснованием каждого.

