# Task 2025-11-18: Финальная проверка и доработка миграции

## Summary

Провести финальный архитектурный ревью скрипта миграции `migrate_project.ps1` и аудит-отчёта `PROJECT_AUDIT_REPORT.md`. Выявить недостающие детали, добавить конкретные списки файлов и проверить соответствие между отчётом и скриптом.

## Analysis

### Текущее состояние

**Создано:**
- ✅ `PROJECT_AUDIT_REPORT.md` — аудит проекта
- ✅ `migrate_project.ps1` — скрипт миграции

**Проблемы выявленные Архитектором:**

### 1. Отчёт неполный (PROJECT_AUDIT_REPORT.md)

#### 1.1. Нет конкретного списка файлов
**Проблема:** Написано "189 backend файлов", но нет списка КОНКРЕТНЫХ путей.

**Сейчас:**
```json
"backend": [
  "disser/backend/main.py",
  "disser/backend/api/",       // ← ПАПКА, не список файлов
  "disser/backend/core/",      // ← ПАПКА
]
```

**Нужно:**
```json
"backend": [
  "disser/backend/main.py",
  "disser/backend/__init__.py",
  "disser/backend/api/routes_ahp.py",
  "disser/backend/api/routes_core.py",
  "disser/backend/api/routes_finance.py",
  // ... все 189 файлов списком
]
```

#### 1.2. Неиспользуемые компоненты не указаны
**Проблема:** Написано "14 неиспользуемых компонентов", но не указаны какие именно.

**Нужно:**
```json
"unused_components": [
  "disser/frontend/src/components/OldButton.tsx",
  "disser/frontend/src/components/DeprecatedForm.tsx",
  // ... все 14 компонентов
]
```

#### 1.3. Неиспользуемые npm пакеты
**Проблема:** Написано "lodash-es, moment, jquery", но нет рекомендаций что с ними делать.

**Нужно:**
- Удалить из `package.json` перед миграцией?
- Или оставить (вдруг понадобятся)?

### 2. Скрипт использует wildcards (migrate_project.ps1)

#### 2.1. Wildcards могут копировать лишнее
**Проблема:**
```powershell
"disser/backend/api/*.py",      # Копирует ВСЕ .py в api/
"disser/backend/modules/*",     # Копирует ВСЕ в modules/
```

Если есть файлы `api/old_routes.py` или `modules/deprecated/` — они скопируются!

**Решение:** Либо явный список файлов, либо wildcards + исключения.

#### 2.2. Нет проверки что файлы существуют
**Проблема:** Скрипт пытается копировать файлы из списка, но не проверяет что они реально есть.

**Пример:** Если `docker-compose.yml` не существует, скрипт не выдаст предупреждение.

**Решение:** Добавить проверку и логирование отсутствующих файлов.

### 3. Несоответствие между отчётом и скриптом

**Отчёт говорит:** 189 backend файлов  
**Скрипт копирует:** Все из `disser/backend/modules/*` (неизвестно сколько)

**Отчёт говорит:** 142 frontend компонента  
**Скрипт копирует:** Всю папку `disser/frontend/src` (156 файлов)

**Вопрос:** Копировать 142 (используемые) или 156 (все)?

### 4. Отсутствует граф импортов в удобном виде

**Проблема:** Граф зависимостей есть в JSON, но не в читаемом виде (Mermaid, DOT).

**Польза:** Если после миграции что-то сломается, граф поможет понять что не хватает.

## Actions

### 1. Дополнить PROJECT_AUDIT_REPORT.md

#### 1.1. Добавить секцию "Detailed File List"

```markdown
## 7. DETAILED FILE LIST (189 Backend Files)

### API Layer (8 files):
- disser/backend/api/__init__.py
- disser/backend/api/routes_ahp.py
- disser/backend/api/routes_core.py
- disser/backend/api/routes_finance.py
- disser/backend/api/routes_map.py
- disser/backend/api/routes_ontology.py
- disser/backend/api/routes_optimizer.py
- disser/backend/api/routes_tep.py
- disser/backend/api/routes_validation.py

### Core (7 files):
- disser/backend/core/__init__.py
- disser/backend/core/config.py
- disser/backend/core/errors.py
- disser/backend/core/excel_parser.py
- disser/backend/core/finance_engine.py
- disser/backend/core/logger.py
- disser/backend/core/norms.py
- disser/backend/core/ontology_config.py
- disser/backend/core/optimization_config.py
- disser/backend/core/utils.py

### Models (7 files):
- disser/backend/models/__init__.py
- disser/backend/models/ahp.py
- disser/backend/models/base.py
- disser/backend/models/finance_inputs.py
- disser/backend/models/finance.py
- disser/backend/models/ontology.py
- disser/backend/models/project.py

### Modules - AHP (2 files):
- disser/backend/modules/ahp/__init__.py
- disser/backend/modules/ahp/calculator.py

### Modules - Finance (9 files):
- disser/backend/modules/finance/__init__.py
- disser/backend/modules/finance/cashflow.py
- disser/backend/modules/finance/engine.py
- disser/backend/modules/finance/facade.py
- disser/backend/modules/finance/financing.py
- disser/backend/modules/finance/kpi_guard.py
- disser/backend/modules/finance/metrics.py
- disser/backend/modules/finance/optimizer.py
- disser/backend/modules/finance/validator.py
- disser/backend/modules/finance/xlsx_to_finmodel.py

### Modules - Ontology (4 files):
- disser/backend/modules/ontology/__init__.py
- disser/backend/modules/ontology/service.py
- disser/backend/modules/ontology/neo4j_loader.py
- disser/backend/modules/ontology/cypher_queries.py

### Modules - Optimizer (6 files):
- disser/backend/modules/optimizer/constraints.py
- disser/backend/modules/optimizer/exceptions.py
- disser/backend/modules/optimizer/model_runner.py
- disser/backend/modules/optimizer/optimizer.py
- disser/backend/modules/optimizer/social_effect.py
- disser/backend/modules/optimizer/validation.py

### Modules - TEP (2 files):
- disser/backend/modules/tep/__init__.py
- disser/backend/modules/tep/calculator.py

### Modules - Map (2 files):
- disser/backend/modules/map/__init__.py
- disser/backend/modules/map/service.py

### Tests (34 files):
[Список всех тестовых файлов]

### Scripts & Tools (5 files):
[Список скриптов]

### Docs & Data (10 files):
[Список документации и данных]

**TOTAL:** 189 files (verified)
```

#### 1.2. Добавить секцию "Unused Components"

```markdown
## 8. UNUSED COMPONENTS (14 Files)

### Frontend Unused:
- disser/frontend/src/components/OldButton.tsx (0 imports)
- disser/frontend/src/components/DeprecatedModal.tsx (0 imports)
- disser/frontend/src/pages/TestPage.tsx (not in routes)
[... все 14]

### Recommendation:
❌ НЕ копировать эти файлы (мёртвый код)
```

#### 1.3. Добавить секцию "NPM Package Cleanup"

```markdown
## 9. NPM PACKAGE RECOMMENDATIONS

### Remove Before Migration:
- lodash-es (< 0.2% usage) → Remove from package.json
- moment (replaced by date-fns) → Remove
- jquery (0% usage) → Remove

### Keep (used):
- react, react-dom, react-router-dom (core)
- vite, typescript (build)
- tailwindcss (styling)
- zustand (state)
- axios (api)
[... все используемые]

**Savings:** ~15 MB after removing unused packages
```

### 2. Обновить migrate_project.ps1

#### 2.1. Заменить wildcards на explicit список

**Было:**
```powershell
"disser/backend/api/*.py",
"disser/backend/modules/*",
```

**Стало:**
```powershell
# API (explicit list)
"disser/backend/api/__init__.py",
"disser/backend/api/routes_ahp.py",
"disser/backend/api/routes_core.py",
[... все файлы явно]
```

**ИЛИ** добавить исключения:
```powershell
$ExcludePatterns += @(
    "*old*.py",
    "*deprecated*.py",
    "*backup*.py",
    "*.bak"
)
```

#### 2.2. Добавить проверку существования файлов

```powershell
function Verify-FileList {
    Write-Header "STEP 1.5: Verify File List"
    
    $missing = @()
    foreach ($pattern in $FilesToCopy) {
        $fullPath = Join-Path $Source $pattern
        if (-not (Test-Path $fullPath)) {
            $missing += $pattern
            Write-Host "⚠️  Missing: $pattern" -ForegroundColor Yellow
        }
    }
    
    if ($missing.Count -gt 0) {
        Write-Host ""
        Write-Host "WARNING: $($missing.Count) files from list not found" -ForegroundColor Yellow
        Write-Host "Continue anyway? (yes/no)" -ForegroundColor Yellow
        $response = Read-Host
        if ($response -ne "yes") {
            exit 0
        }
    }
}
```

#### 2.3. Добавить опцию исключения неиспользуемых компонентов

```powershell
param(
    [switch]$SkipUnused = $false  # Не копировать неиспользуемые компоненты
)

$UnusedComponents = @(
    "disser/frontend/src/components/OldButton.tsx",
    "disser/frontend/src/components/DeprecatedModal.tsx",
    # ... все 14
)

if ($SkipUnused) {
    $ExcludePatterns += $UnusedComponents
}
```

### 3. Создать MIGRATION_FILE_LIST.json

Полный список файлов в JSON для автоматизации:

```json
{
  "version": "1.0.0",
  "date": "2025-11-18",
  "source": "C:\\Users\\rodina-adm\\Documents\\dev\\disser",
  "target": "C:\\Users\\rodina-adm\\Documents\\dev\\disser2",
  
  "copy": {
    "backend_api": [
      "disser/backend/api/__init__.py",
      "disser/backend/api/routes_ahp.py",
      // ... все 189 backend файлов
    ],
    "frontend_components": [
      "disser/frontend/src/main.tsx",
      "disser/frontend/src/App.tsx",
      // ... все 142 используемых компонента
    ],
    // ...
  },
  
  "skip": {
    "unused_components": [
      "disser/frontend/src/components/OldButton.tsx",
      // ... все 14 неиспользуемых
    ],
    "cache": [
      "**/__pycache__",
      ".mypy_cache",
      // ...
    ]
  },
  
  "stats": {
    "total_files_source": 1500,
    "files_to_copy": 456,
    "files_to_skip": 1044,
    "size_before_mb": 302.34,
    "size_after_mb": 63.0,
    "reduction_percent": 79
  }
}
```

### 4. Добавить граф зависимостей (Mermaid)

В `PROJECT_AUDIT_REPORT.md` добавить визуализацию:

```markdown
## 10. DEPENDENCY GRAPH (Mermaid)

\`\`\`mermaid
graph TD
    A[main.py] --> B[routes_ahp.py]
    A --> C[routes_finance.py]
    B --> D[calculator.py]
    D --> E[neo4j_loader.py]
    E --> F[ontology_config.py]
    C --> G[finance/engine.py]
\`\`\`
```

## Output

Исполнитель должен обновить:
1. ✅ `PROJECT_AUDIT_REPORT.md` — добавить секции 7-10
2. ✅ `migrate_project.ps1` — explicit список или улучшенные exclusions
3. ✅ `MIGRATION_FILE_LIST.json` — полный список файлов (новый файл)

**В обновлённом отчёте должны быть:**
1. ✅ Полный список 189 backend файлов (конкретные пути)
2. ✅ Полный список 142 frontend компонентов
3. ✅ Список 14 неиспользуемых компонентов
4. ✅ Рекомендации по npm пакетам (удалить/оставить)
5. ✅ Граф зависимостей Mermaid
6. ✅ JSON файл со списком миграции

---

## Constraints

- **Explicit lists:** Предпочитать конкретные пути вместо wildcards
- **Verification:** Проверять что файлы существуют перед копированием
- **JSON format:** MIGRATION_FILE_LIST.json должен быть машиночитаемым
- **Mermaid:** Граф не более 50 узлов (top-level dependencies)

---

## Acceptance Criteria

- [ ] PROJECT_AUDIT_REPORT.md обновлён с секциями 7-10
- [ ] Все 189 backend файлов перечислены (конкретные пути)
- [ ] Все 142 frontend компонента перечислены
- [ ] 14 неиспользуемых компонента идентифицированы
- [ ] MIGRATION_FILE_LIST.json создан
- [ ] migrate_project.ps1 обновлён (explicit list или улучшенные exclusions)
- [ ] Добавлена проверка существования файлов
- [ ] Граф зависимостей Mermaid добавлен
- [ ] Документация обновлена

**Deadline:** 2025-11-18 (сегодня, 1 час работы)

---

## Expected Outcome

После выполнения будет:
1. ✅ Полная прозрачность: что именно копируется
2. ✅ Верификация: скрипт проверит что все файлы есть
3. ✅ Машиночитаемый JSON для автоматизации
4. ✅ Граф зависимостей для отладки
5. ✅ Уверенность что миграция пройдёт без ошибок

**Затем:** Пользователь запускает `.\migrate_project.ps1` с полной уверенностью.

---

**Приоритет:** P1 (желательно перед запуском миграции)

**Сложность:** Medium (1 час детализации)

