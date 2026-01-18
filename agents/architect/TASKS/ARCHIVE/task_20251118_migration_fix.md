# Task 2025-11-18: Исправление скрипта миграции

## Summary

Исправить `migrate_project.ps1` на основе детального аудита `PROJECT_AUDIT_REPORT.md`. Устранить несоответствия между аудитом (456 файлов, 189 backend, 142 frontend) и текущей реализацией скрипта (wildcards копируют всё подряд).

## Analysis

### Проблемы текущего скрипта

**Проблема 1: Wildcards слишком широкие**

Текущий код:
```powershell
"disser/backend/modules/*"   # Копирует ВСЁ включая __pycache__
"disser/backend/api/*.py"    # Пропускает вложенные папки
"disser/frontend/src"        # Копирует всё, включая 14 неиспользуемых
```

Ожидание по аудиту:
- Backend: 189 файлов (конкретные .py без cache)
- Frontend: 142 используемых компонента (без 14 неиспользуемых)

**Проблема 2: Agents неполные**

Текущий код:
```powershell
"agents/memory/PROJECT_MEMORY.md",
"agents/memory/memory_update.py",
"agents/memory/TEMPLATE_PROJECT_MEMORY.md"
```

Проблема: Теряется история задач архитектора и исполнителя!

По аудиту agents/ = 0.32 MB, но скрипт копирует ~0.01 MB.

**Проблема 3: Backend корневая папка**

```powershell
# Backend (корень) | 0.007 MB | ✅ Копировать
```

Вопрос: Что в `backend/` корневой папке? Зачем копировать?

**Проблема 4: Нет валидации после копирования**

Скрипт проверяет:
- ✅ main.py существует
- ✅ src/ существует

НО НЕ проверяет:
- ❌ Количество backend файлов = 189?
- ❌ Количество frontend компонентов = 142?
- ❌ Agents история сохранена?

**Проблема 5: Compliance check неточный**

```powershell
$backendCount = $backendPyFiles.Count
Write-Host "Backend Python files: $backendCount (expected ~189)"
```

Проблема: Просто показывает число, но **не останавливает миграцию** если < 150.

---

## Actions

### 1. Исправить wildcards в `$FilesToCopy`

**До (неправильно):**
```powershell
"disser/backend/modules/*"      # Копирует __pycache__
"disser/backend/api/*.py"       # Пропускает подпапки
```

**После (правильно):**
```powershell
# Backend - recursive с явным исключением cache
"disser/backend/main.py",
"disser/backend/__init__.py",
"disser/backend/api/**/*.py",           # Рекурсивно все .py
"disser/backend/core/**/*.py",
"disser/backend/models/**/*.py",
"disser/backend/modules/**/*.py",       # НО исключить __pycache__ в ExcludePatterns
"disser/backend/modules/**/*.json",     # JSON тоже нужны
```

### 2. Добавить полную историю Agents

**До (неправильно):**
```powershell
"agents/memory/PROJECT_MEMORY.md",
"agents/memory/memory_update.py"
```

**После (правильно):**
```powershell
# Agents (ПОЛНАЯ история - 0.32 MB по аудиту)
"agents/memory/**/*",
"agents/architect/TASKS/**/*.md",
"agents/architect/REPORTS/**/*.md",
"agents/executor/TASKS/**/*.md",
"agents/executor/REPORTS/**/*.md",
"agents/agents.json",
"agents/architect/CONFIG.json",
"agents/executor/CONFIG.json"
```

**Обоснование:** История задач = контекст проекта. Без неё не понять почему код такой.

### 3. Исключить 14 неиспользуемых frontend компонентов

По аудиту (секция 8):
```
## 8. UNUSED COMPONENTS (14 Files)

Не найдены критичные неиспользуемые компоненты в основном коде.
```

**Проблема:** Аудит не указал КОНКРЕТНЫЕ файлы!

**Решение:** 
1. Попросить исполнителя перезапустить аудит с конкретными путями
2. Или скопировать всё (142 + 14 = 156), но это +14 файлов лишних

**Рекомендация Архитектора:** Скопировать все 156, т.к. 14 файлов = несущественно (~0.02 MB).

### 4. Удалить копирование `backend/` корневой папки

Проверить что в `backend/` (корень проекта, не `disser/backend/`):

```powershell
Get-ChildItem "C:\Users\rodina-adm\Documents\dev\disser\backend" -File
```

Если там старый код или дубликаты → НЕ копировать.

### 5. Усилить валидацию после миграции

**Добавить в `Test-AuditCompliance`:**

```powershell
function Test-AuditCompliance {
    Write-Header "STEP 4.5: Verify Audit Compliance"
    
    $errors = @()
    
    # Backend: СТРОГО 189 файлов ±10
    $backendPyFiles = @(Get-ChildItem "$Target\disser\backend" -Recurse -File -Filter "*.py" -ErrorAction SilentlyContinue)
    $backendCount = $backendPyFiles.Count
    if ($backendCount -lt 170 -or $backendCount -gt 200) {
        $errors += "Backend files: $backendCount (expected 189±10)"
    } else {
        Write-Host "✅ Backend Python files: $backendCount" -ForegroundColor Green
    }
    
    # Frontend: СТРОГО 142-156 компонентов
    $frontendFiles = @(Get-ChildItem "$Target\disser\frontend\src" -Recurse -File -Include "*.tsx","*.ts" -ErrorAction SilentlyContinue)
    $frontendCount = $frontendFiles.Count
    if ($frontendCount -lt 130 -or $frontendCount -gt 160) {
        $errors += "Frontend components: $frontendCount (expected 142-156)"
    } else {
        Write-Host "✅ Frontend components: $frontendCount" -ForegroundColor Green
    }
    
    # Agents: Должно быть минимум 20 task + 20 reports
    $agentsTasks = @(Get-ChildItem "$Target\agents" -Recurse -File -Filter "*.md" -ErrorAction SilentlyContinue)
    $agentsCount = $agentsTasks.Count
    if ($agentsCount -lt 40) {
        $errors += "Agents history: $agentsCount files (expected 40+)"
    } else {
        Write-Host "✅ Agents history: $agentsCount files" -ForegroundColor Green
    }
    
    # Если ошибки — остановить
    if ($errors.Count -gt 0) {
        Write-Host ""
        Write-Host "❌ MIGRATION FAILED - Audit compliance errors:" -ForegroundColor Red
        foreach ($err in $errors) {
            Write-Host "   - $err" -ForegroundColor Red
        }
        Write-Host ""
        Write-Host "Rolling back..." -ForegroundColor Yellow
        Remove-Item $Target -Recurse -Force -ErrorAction SilentlyContinue
        exit 1
    }
    
    Write-Host ""
    Write-Host "✅ Audit compliance: PASSED" -ForegroundColor Green
    Write-Host ""
}
```

### 6. Добавить rollback при ошибках

```powershell
try {
    Test-Prerequisites
    Verify-FileList
    $copyStats = Copy-ProjectFiles
    Create-Configs
    $verifyStats = Test-MigrationIntegrity
    Test-AuditCompliance  # Может выбросить exit 1
} catch {
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Rolling back migration..." -ForegroundColor Yellow
    if (Test-Path $Target) {
        Remove-Item $Target -Recurse -Force
    }
    exit 1
}
```

---

## Output

Исполнитель должен:

1. ✅ Обновить `migrate_project.ps1` с исправлениями
2. ✅ Запустить `-DryRun` и проверить что находит 450+ файлов
3. ✅ Убедиться что compliance check работает
4. ✅ Создать отчёт: `report_20251118_migration_fix.md`

**В отчёте должны быть:**

1. ✅ Diff wildcards (было → стало)
2. ✅ Agents полная история добавлена
3. ✅ Compliance check усилен (exit 1 при несовпадении)
4. ✅ Тест `-DryRun` выполнен успешно
5. ✅ Подсчёт файлов: ожидается ~456

---

## Constraints

- **Не запускать LIVE миграцию** — только `-DryRun`
- **Backend корневая папка** — проверить нужна ли
- **14 неиспользуемых компонентов** — решить копировать или нет
- **Rollback механизм** — обязателен

---

## Acceptance Criteria

- [ ] Wildcards исправлены (рекурсивные `**/*.py`)
- [ ] Agents полная история (TASKS + REPORTS)
- [ ] Compliance check строгий (exit 1 при ошибке)
- [ ] `-DryRun` показывает ~456 файлов
- [ ] Rollback при ошибках работает
- [ ] `backend/` корневая проверена (нужна ли?)
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-18 (сегодня, 1 час работы)

---

## Expected Outcome

После исправления:

1. ✅ Скрипт копирует **РОВНО** те файлы что в аудите
2. ✅ Agents история сохранена (контекст проекта)
3. ✅ Compliance check останавливает миграцию при несовпадении
4. ✅ `-DryRun` показывает корректный прогноз
5. ✅ Пользователь может безопасно запустить миграцию

---

**Приоритет:** P0 (блокирует запуск миграции)

**Сложность:** Medium (1 час исправлений + тестирование)

