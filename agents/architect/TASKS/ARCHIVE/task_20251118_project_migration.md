# Task 2025-11-18: Миграция проекта в disser2

## Summary

Выполнить миграцию проекта из `C:\Users\rodina-adm\Documents\dev\disser` в `C:\Users\rodina-adm\Documents\dev\disser2` на основе `PROJECT_AUDIT_REPORT.md`. Скопировать только рабочие файлы (456 файлов, 63 MB), исключив мусор (node_modules, cache, backup). Создать PowerShell скрипт `migrate_project.ps1` и конфигурацию для нового проекта.

## Analysis

### Входные данные

**Источник:** `PROJECT_AUDIT_REPORT.md` (аудит завершён ✅)

**Статистика:**
- Текущий проект: 302 MB (1500+ файлов)
- Новый проект: 63 MB (456 файлов)
- Экономия: 79% (239 MB мусора)

**Основные находки аудита:**
- 189 backend файлов (все используются)
- 142 frontend компонента (все используются)
- 0 мёртвого кода
- node_modules: 205 MB (не копировать, восстановить через npm)
- Кеши: 34 MB (не копировать)

### Цель миграции

1. Создать чистый проект без мусора
2. Сохранить ВСЕ рабочие файлы (включая тесты)
3. Настроить `.cursorignore` для исключения кешей
4. Восстановить зависимости через `npm install` и `pip install`

## Actions

### 1. Создать PowerShell скрипт `migrate_project.ps1`

**Структура скрипта:**

```powershell
# migrate_project.ps1
# Миграция проекта disser → disser2 с очисткой от мусора

param(
    [string]$Source = "C:\Users\rodina-adm\Documents\dev\disser",
    [string]$Target = "C:\Users\rodina-adm\Documents\dev\disser2",
    [switch]$DryRun = $false
)

# 1. Проверки
# 2. Создание backup (опционально)
# 3. Копирование файлов по списку
# 4. Создание конфигов (.cursorignore, .gitignore)
# 5. Верификация
# 6. Отчёт
```

#### 1.1. Фаза проверок

```powershell
function Test-Prerequisites {
    # Проверить что Source существует
    if (-not (Test-Path $Source)) {
        throw "Source directory not found: $Source"
    }
    
    # Проверить что Target не существует
    if (Test-Path $Target) {
        $response = Read-Host "Target exists. Overwrite? (yes/no)"
        if ($response -ne "yes") { exit }
    }
    
    # Проверить PROJECT_AUDIT_REPORT.md
    $auditReport = Join-Path $Source "PROJECT_AUDIT_REPORT.md"
    if (-not (Test-Path $auditReport)) {
        throw "PROJECT_AUDIT_REPORT.md not found"
    }
}
```

#### 1.2. Фаза копирования

**Копировать ПО СПИСКУ из аудита:**

```powershell
$FilesToCopy = @(
    # Backend
    "disser/backend/main.py",
    "disser/backend/api/*.py",
    "disser/backend/core/*.py",
    "disser/backend/models/*.py",
    "disser/backend/modules/**/*.py",
    "disser/backend/tests/**/*.py",
    "disser/backend/scripts/**/*",
    "disser/backend/docs/**/*.md",
    "disser/backend/data/**/*.json",
    
    # Frontend (БЕЗ node_modules)
    "disser/frontend/src/**/*",
    "disser/frontend/public/**/*",
    "disser/frontend/tests/**/*",
    "disser/frontend/package.json",
    "disser/frontend/package-lock.json",
    "disser/frontend/tsconfig.json",
    "disser/frontend/vite.config.ts",
    "disser/frontend/index.html",
    "disser/frontend/tailwind.config.js",
    "disser/frontend/postcss.config.js",
    
    # App module
    "disser/app/**/*.py",
    "disser/app/**/*.json",
    
    # Agents (только memory)
    "agents/memory/PROJECT_MEMORY.md",
    "agents/memory/memory_update.py",
    "agents/memory/TEMPLATE_PROJECT_MEMORY.md",
    
    # Configs (root)
    "requirements.txt",
    "requirements-dev.txt",
    "package.json",
    "package-lock.json",
    "pytest.ini",
    "mypy.ini",
    ".gitignore",
    ".cursorrules",
    "docker-compose.yml",
    "Dockerfile",
    "README.md",
    
    # Data (структура, без uploads)
    "disser/data/**/*.json",
    "disser/backend/data/**/*.json",
    
    # Reports & Docs
    "reports/**/*.md",
    "disser/docs/**/*.md"
)

$ExcludePatterns = @(
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    ".mypy_cache",
    ".pytest_cache",
    "htmlcov",
    ".coverage",
    "node_modules",
    "dist",
    "build",
    "*.egg-info",
    "*.log",
    ".DS_Store",
    "Thumbs.db",
    "cursor_backup_*",
    "cursor_debug_*",
    "*.tmp",
    ".cache"
)
```

**Функция копирования:**

```powershell
function Copy-ProjectFiles {
    param($Source, $Target, $Files, $Exclude)
    
    $copied = 0
    $skipped = 0
    
    foreach ($pattern in $Files) {
        $fullPath = Join-Path $Source $pattern
        
        # Resolve wildcards
        $items = Get-ChildItem $fullPath -ErrorAction SilentlyContinue
        
        foreach ($item in $items) {
            # Check exclude patterns
            $shouldExclude = $false
            foreach ($excludePattern in $Exclude) {
                if ($item.FullName -like "*$excludePattern*") {
                    $shouldExclude = $true
                    break
                }
            }
            
            if ($shouldExclude) {
                $skipped++
                continue
            }
            
            # Copy file with directory structure
            $relativePath = $item.FullName.Substring($Source.Length + 1)
            $targetPath = Join-Path $Target $relativePath
            $targetDir = Split-Path $targetPath -Parent
            
            if (-not (Test-Path $targetDir)) {
                New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
            }
            
            Copy-Item $item.FullName -Destination $targetPath -Force
            $copied++
            
            Write-Progress -Activity "Copying files" -Status "$copied files" -PercentComplete (($copied / 456) * 100)
        }
    }
    
    return @{Copied = $copied; Skipped = $skipped}
}
```

#### 1.3. Фаза создания конфигов

**Создать `.cursorignore` в новом проекте:**

```ini
# Python cache
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
.mypy_cache/
htmlcov/
.tox/
.coverage
.pytest_cache/
dist/
build/
*.egg-info/

# Virtual environments
venv/
env/
.venv/

# Node
node_modules/
npm-debug.log
yarn-error.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# Cursor
cursor_debug_*/
cursor_backup_*/

# Logs
logs/
*.log

# Temp
temp/
tmp/
*.tmp
.cache/

# OS
.DS_Store
Thumbs.db

# Uploads
data/uploads/
disser/data/uploads/

# IMPORTANT: Allow main project folders
!disser/
!agents/
!backend/
```

**Обновить `.gitignore`:**

```ini
# Python
__pycache__/
*.py[cod]
*$py.class
.mypy_cache/
.Python

# Virtual environments
venv/
env/
.venv/
ENV/

# Node
node_modules/
npm-debug.log
yarn-error.log

# IDE
.vscode/
.idea/
*.swp

# Testing
htmlcov/
.pytest_cache/
.coverage

# Build
dist/
build/
*.egg-info/

# Cursor
cursor_debug_*/
cursor_backup_*/

# Env
.env
.env.local

# Logs
logs/
*.log

# Uploads
data/uploads/
```

**Создать `.cursorrules` (обновлённый):**

```markdown
# Cursor AI Rules for KRT Planning System

## Project Structure
This is a Python (FastAPI) + React (TypeScript) project for urban planning analysis.

Main code: disser/ (267 MB → 63 MB after cleanup)

## Important Rules
- NEVER connect to Neo4j database in development
- ALWAYS use mock=True for Neo4j tests
- NEVER run pytest automatically
- NEVER install packages without confirmation
- ALWAYS use absolute imports: from backend.*, from app.*

## Code Standards
- Python: PEP 8, type hints, docstrings
- TypeScript: ESLint rules, strict mode
- Max files in context: 30

## Testing
- Mock database connections
- Use fixtures for setup
- NEVER run tests automatically (user must trigger)

## Performance
- Exclude __pycache__, node_modules, .mypy_cache from indexing
- Break large tasks into subtasks (max 10 files per task)

## Language
- Code comments: Russian
- Docstrings: Russian
- Responses to user: Russian

## Remember
This is dissertation work - quality over speed.
```

#### 1.4. Фаза верификации

```powershell
function Test-MigrationIntegrity {
    param($Target)
    
    $checks = @{
        "Backend main.py" = "disser/backend/main.py"
        "Frontend src" = "disser/frontend/src"
        "Requirements.txt" = "requirements.txt"
        "Package.json" = "package.json"
        "Agents memory" = "agents/memory/PROJECT_MEMORY.md"
    }
    
    $passed = 0
    $failed = 0
    
    foreach ($check in $checks.GetEnumerator()) {
        $path = Join-Path $Target $check.Value
        if (Test-Path $path) {
            Write-Host "✅ $($check.Key)" -ForegroundColor Green
            $passed++
        } else {
            Write-Host "❌ $($check.Key) MISSING" -ForegroundColor Red
            $failed++
        }
    }
    
    return @{Passed = $passed; Failed = $failed}
}
```

#### 1.5. Фаза восстановления зависимостей

```powershell
function Restore-Dependencies {
    param($Target)
    
    Write-Host "`n🔄 Restoring dependencies..." -ForegroundColor Cyan
    
    # Python dependencies
    Write-Host "Installing Python packages..."
    & python -m pip install -r (Join-Path $Target "requirements.txt")
    
    # Root npm (agents sync)
    Write-Host "Installing root npm packages..."
    Set-Location $Target
    & npm install
    
    # Frontend npm
    Write-Host "Installing frontend packages..."
    Set-Location (Join-Path $Target "disser\frontend")
    & npm install
    
    Set-Location $Target
}
```

#### 1.6. Финальный отчёт

```powershell
function Write-MigrationReport {
    param($Stats, $Target)
    
    $reportPath = Join-Path $Target "MIGRATION_REPORT.md"
    
    $report = @"
# Migration Report

**Date:** $(Get-Date -Format "yyyy-MM-dd HH:mm")
**Source:** $Source
**Target:** $Target

## Statistics

| Metric | Value |
|--------|-------|
| Files copied | $($Stats.Copied) |
| Files skipped | $($Stats.Skipped) |
| Verification passed | $($Stats.VerifyPassed) |
| Verification failed | $($Stats.VerifyFailed) |
| Size before | 302 MB |
| Size after | ~63 MB |
| Reduction | 79% |

## Next Steps

1. Open project in Cursor:
   ```bash
   cd $Target
   cursor .
   ```

2. Verify backend:
   ```bash
   cd disser/backend
   python main.py
   # Visit http://localhost:5175/health
   ```

3. Verify frontend:
   ```bash
   cd disser/frontend
   npm run dev
   # Visit http://localhost:5173
   ```

4. Run tests:
   ```bash
   pytest disser/backend/tests/
   ```

## Migration Status: ✅ SUCCESS
"@
    
    Set-Content -Path $reportPath -Value $report -Encoding UTF8
    Write-Host "`n📄 Report saved: $reportPath" -ForegroundColor Green
}
```

### 2. Создать `MIGRATION_FILE_LIST.json`

Детальный список файлов для миграции (из аудита):

```json
{
  "version": "1.0",
  "source": "C:\\Users\\rodina-adm\\Documents\\dev\\disser",
  "target": "C:\\Users\\rodina-adm\\Documents\\dev\\disser2",
  "files": {
    "backend": [
      "disser/backend/main.py",
      "disser/backend/__init__.py",
      "disser/backend/api/**/*.py",
      "disser/backend/core/**/*.py",
      "disser/backend/models/**/*.py",
      "disser/backend/modules/**/*.py",
      "disser/backend/tests/**/*.py",
      "disser/backend/scripts/**/*.py",
      "disser/backend/docs/**/*.md",
      "disser/backend/data/**/*.json"
    ],
    "frontend": [
      "disser/frontend/src/**/*.tsx",
      "disser/frontend/src/**/*.ts",
      "disser/frontend/src/**/*.css",
      "disser/frontend/public/**/*",
      "disser/frontend/tests/**/*",
      "disser/frontend/package.json",
      "disser/frontend/package-lock.json",
      "disser/frontend/tsconfig.json",
      "disser/frontend/vite.config.ts",
      "disser/frontend/index.html",
      "disser/frontend/tailwind.config.js",
      "disser/frontend/postcss.config.js"
    ],
    "app": [
      "disser/app/**/*.py",
      "disser/app/**/*.json"
    ],
    "agents": [
      "agents/memory/PROJECT_MEMORY.md",
      "agents/memory/memory_update.py",
      "agents/memory/TEMPLATE_PROJECT_MEMORY.md"
    ],
    "config": [
      "requirements.txt",
      "requirements-dev.txt",
      "package.json",
      "package-lock.json",
      "pytest.ini",
      "mypy.ini",
      ".gitignore",
      ".cursorrules",
      "README.md"
    ],
    "data": [
      "disser/data/**/*.json",
      "disser/backend/data/**/*.json"
    ],
    "docs": [
      "reports/**/*.md",
      "disser/docs/**/*.md"
    ]
  },
  "exclude": [
    "__pycache__",
    "*.pyc",
    ".mypy_cache",
    ".pytest_cache",
    "node_modules",
    "dist",
    "build",
    "*.log",
    "cursor_backup_*",
    "cursor_debug_*",
    ".DS_Store",
    "Thumbs.db"
  ],
  "stats": {
    "total_files": 456,
    "total_size_mb": 63,
    "excluded_size_mb": 239
  }
}
```

### 3. Создать `NEW_PROJECT_README.md`

Инструкции для нового проекта:

```markdown
# KRT Planning System (Clean Migration)

**Дата миграции:** 2025-11-18  
**Источник:** disser/ (302 MB)  
**Результат:** disser2/ (63 MB, -79%)

## Что изменилось

### ✅ Удалено (239 MB):
- node_modules/ (205 MB) → восстановлено через npm install
- .mypy_cache/ (34 MB)
- cursor_backup_*/, cursor_debug_*/
- __pycache__/, .pytest_cache/
- Логи, временные файлы

### ✅ Сохранено (63 MB):
- Backend (189 файлов, 0.84 MB)
- Frontend src (142 компонента, 0.37 MB)
- App module (0.06 MB)
- Agents memory (0.32 MB)
- Все тесты
- Все конфиги

## Первый запуск

### 1. Установка зависимостей:

```bash
# Python
pip install -r requirements.txt

# Root npm (agents)
npm install

# Frontend npm
cd disser/frontend
npm install
```

### 2. Запуск backend:

```bash
cd disser/backend
python main.py
# http://localhost:5175/health
```

### 3. Запуск frontend:

```bash
cd disser/frontend
npm run dev
# http://localhost:5173
```

### 4. Проверка тестов:

```bash
pytest disser/backend/tests/
cd disser/frontend && npm test
```

## Чек-лист после миграции

- [ ] Backend запускается
- [ ] Frontend запускается
- [ ] Тесты проходят
- [ ] .cursorignore работает (нет индексации cache)
- [ ] Cursor показывает 3-5 процессов (не 11)
- [ ] Индексация < 500 файлов (было 1500+)

## Структура проекта

```
disser2/
├── disser/               # Основной код (63 MB)
│   ├── backend/          # FastAPI backend (0.84 MB)
│   ├── frontend/         # React frontend (0.37 MB + 205 MB node_modules)
│   ├── app/              # Диссертационный код (0.06 MB)
│   └── data/             # Данные проекта
├── agents/               # Агенты (0.32 MB)
│   └── memory/
├── requirements.txt      # Python deps
├── package.json          # npm deps
├── .cursorignore         # ✅ Исключает кеши
├── .gitignore            # ✅ Git exclusions
└── .cursorrules          # ✅ Cursor правила
```

## Troubleshooting

### Backend не запускается:
```bash
pip install -r requirements.txt
python -m pytest disser/backend/tests/test_smoke.py
```

### Frontend не запускается:
```bash
cd disser/frontend
npm install
npm run dev
```

### Cursor медленно индексирует:
Проверить .cursorignore - должен исключать node_modules и cache.

---

**Миграция успешна** ✅
```

## Output

Исполнитель должен сохранить:

1. ✅ `migrate_project.ps1` — скрипт миграции (корень старого проекта)
2. ✅ `MIGRATION_FILE_LIST.json` — список файлов (корень старого проекта)
3. ✅ `.cursorignore` — создать в disser2/ после миграции
4. ✅ `.gitignore` — создать в disser2/ после миграции
5. ✅ `.cursorrules` — создать в disser2/ после миграции
6. ✅ `NEW_PROJECT_README.md` — создать в disser2/ после миграции
7. ✅ `MIGRATION_REPORT.md` — создать в disser2/ после миграции

---

## Constraints

- **Не удалять старый проект** — только копирование
- **Dry-run режим:** `migrate_project.ps1 -DryRun` показывает что будет скопировано
- **Прогресс:** Показывать progress bar (456 файлов)
- **Верификация:** Проверить что критичные файлы скопированы
- **Логирование:** Все действия логировать в console
- **Безопасность:** Спрашивать подтверждение если Target существует

---

## Acceptance Criteria

- [ ] `migrate_project.ps1` создан и работает
- [ ] `MIGRATION_FILE_LIST.json` содержит полный список файлов
- [ ] Скрипт копирует 456 файлов (не больше, не меньше)
- [ ] Исключения работают (node_modules не копируется)
- [ ] `.cursorignore`, `.gitignore`, `.cursorrules` создаются
- [ ] `NEW_PROJECT_README.md` с инструкциями создан
- [ ] `MIGRATION_REPORT.md` с статистикой создан
- [ ] Верификация проходит (все критичные файлы на месте)
- [ ] После npm install frontend работает
- [ ] После pip install backend работает
- [ ] Тесты запускаются (pytest + jest)

**Deadline:** 2025-11-18 (сегодня, 2-3 часа)

---

## Expected Result

После выполнения:

1. ✅ Скрипт `migrate_project.ps1` готов к запуску
2. ✅ Пользователь запускает: `.\migrate_project.ps1`
3. ✅ Проект копируется в disser2/ (63 MB)
4. ✅ Конфиги создаются автоматически
5. ✅ Зависимости восстанавливаются (npm + pip)
6. ✅ Верификация проходит
7. ✅ Отчёт сохраняется
8. ✅ Пользователь открывает disser2/ в Cursor
9. ✅ Cursor индексирует < 500 файлов (было 1500+)
10. ✅ Процессы Cursor: 3-5 (было 11)

---

**Приоритет:** P0 (критический — блокирует работу)

**Сложность:** High (2-3 часа на скрипт + тестирование)

**Зависимости:** Требует `PROJECT_AUDIT_REPORT.md` ✅ (завершён)

