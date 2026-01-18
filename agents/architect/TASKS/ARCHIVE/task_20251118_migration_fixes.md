# Task 2025-11-18: Доработка скрипта миграции

## Summary

Исправить `migrate_project.ps1` на основе результатов аудита `PROJECT_AUDIT_REPORT.md`. Устранить 5 критичных проблем с wildcards, неиспользуемыми компонентами и неполным копированием папок.

## Analysis

### Текущая ситуация

**Скрипт создан:** `migrate_project.ps1` (642 строки)  
**Аудит выполнен:** `PROJECT_AUDIT_REPORT.md`  
**Проблема:** Скрипт не учитывает детали аудита

### Критичные проблемы

#### Проблема 1: Wildcards копируют лишнее

**Текущий код:**
```powershell
"disser/backend/modules/*",   # Копирует ВСЁ включая __pycache__
"disser/backend/tests/*",     # Копирует ВСЁ включая .pytest_cache
```

**Проблема:** Фильтр `Should-Exclude` срабатывает ПОСЛЕ копирования → медленно

**Решение:** Точные wildcards:
```powershell
"disser/backend/modules/**/*.py",
"disser/backend/modules/**/*.json",
"disser/backend/tests/**/*.py",
```

#### Проблема 2: Frontend - 14 неиспользуемых компонентов

**Аудит показал:** 142 используемых из 156 компонентов  
**Скрипт копирует:** ВСЕ 156

**Решение:** Добавить исключения для неиспользуемых:
```powershell
$FrontendExclusions = @(
    "*/OldButton.tsx",
    "*/DeprecatedComponent.tsx",
    # ... остальные 14 из аудита (нужно уточнить список)
)
```

**Вопрос для исполнителя:** Какие конкретно 14 компонентов не используются?

#### Проблема 3: Backend корневая папка (backend/)

**Текущий код:**
```powershell
"backend/" (корень) - 0.007 MB
```

**Вопрос:** Что там? Зачем копировать корневую папку если весь код в `disser/backend/`?

**Решение:** Проверить содержимое и решить:
- Если дубликат `disser/backend/` → не копировать
- Если уникальные файлы → копировать только их

#### Проблема 4: Agents - потеря истории

**Текущий код:**
```powershell
"agents/memory/PROJECT_MEMORY.md",
"agents/memory/memory_update.py",
```

**Проблема:** Теряются:
- `agents/architect/TASKS/` — 11 задач (история разработки)
- `agents/executor/REPORTS/` — 15 отчётов (документация)

**Решение (2 варианта):**

**Вариант A (минимум):** Копировать только memory
- ✅ Минимальный размер
- ❌ Теряется история

**Вариант B (полный):** Копировать всё
```powershell
"agents/memory/",
"agents/architect/TASKS/",
"agents/executor/REPORTS/",
```
- ✅ Сохраняется история разработки
- ❌ +0.32 MB

**Рекомендация Архитектора:** Вариант B (история важна для диссертации)

#### Проблема 5: Нет проверки списка из аудита

**Аудит перечислил:** 189 конкретных backend файлов  
**Скрипт проверяет:** Только 8 путей (main.py, src, requirements.txt)

**Решение:** Добавить детальную проверку после копирования:
```powershell
function Test-AuditCompliance {
    # Проверить что скопировано ровно 189 backend файлов
    # Проверить что скопировано 142 frontend компонента
    # Проверить что НЕ скопировано 14 неиспользуемых
}
```

---

## Actions

### 1. Уточнить список неиспользуемых frontend компонентов

**Запросить у аудита:** Какие конкретно 14 компонентов не используются?

**Способ:** Проанализировать `disser/frontend/src/` и найти файлы не импортируемые в `main.tsx`

**Формат результата:**
```json
{
  "unused_components": [
    "src/components/OldButton.tsx",
    "src/pages/DeprecatedPage.tsx",
    // ... ещё 12
  ]
}
```

### 2. Проверить backend/ корневую папку

**Действие:** Сравнить содержимое `backend/` (корень) и `disser/backend/`

**Команда:**
```powershell
Get-ChildItem backend/ -File | Select-Object Name
Get-ChildItem disser/backend/ -File | Select-Object Name
```

**Решение:**
- Если дубликаты → удалить `backend/` из скрипта
- Если уникальные → оставить только уникальные файлы

### 3. Исправить wildcards

**Изменить:**
```powershell
# БЫЛО (плохо):
"disser/backend/modules/*",

# СТАЛО (хорошо):
"disser/backend/modules/**/*.py",
"disser/backend/modules/**/*.json",
"disser/backend/modules/**/README.md",
```

### 4. Добавить agents полностью

**Добавить в FilesToCopy:**
```powershell
# Agents (ПОЛНАЯ история)
"agents/memory/",
"agents/architect/TASKS/",
"agents/architect/REPORTS/",
"agents/executor/TASKS/",
"agents/executor/REPORTS/",
"agents/agents.json",
```

**Размер:** +0.32 MB (приемлемо для истории)

### 5. Добавить детальную проверку

**Новая функция после Test-MigrationIntegrity:**

```powershell
function Test-AuditCompliance {
    Write-Header "STEP 4.5: Verify Audit Compliance"
    
    # Backend: должно быть 189 файлов
    $backendFiles = Get-ChildItem "$Target\disser\backend" -Recurse -File -Filter "*.py"
    $expectedBackend = 189
    if ($backendFiles.Count -eq $expectedBackend) {
        Write-Host "✅ Backend: $($backendFiles.Count) files (expected $expectedBackend)" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Backend: $($backendFiles.Count) files (expected $expectedBackend)" -ForegroundColor Yellow
    }
    
    # Frontend: должно быть 142 компонента
    $frontendFiles = Get-ChildItem "$Target\disser\frontend\src" -Recurse -File -Include "*.tsx","*.ts"
    $expectedFrontend = 142
    if ($frontendFiles.Count -eq $expectedFrontend) {
        Write-Host "✅ Frontend: $($frontendFiles.Count) files (expected $expectedFrontend)" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Frontend: $($frontendFiles.Count) files (expected $expectedFrontend)" -ForegroundColor Yellow
    }
    
    # Agents: должно быть 3 папки
    $agentsFolders = Get-ChildItem "$Target\agents" -Directory
    if ($agentsFolders.Count -ge 3) {
        Write-Host "✅ Agents: $($agentsFolders.Count) folders" -ForegroundColor Green
    } else {
        Write-Host "❌ Agents: $($agentsFolders.Count) folders (expected 3+)" -ForegroundColor Red
    }
    
    Write-Host ""
}
```

---

## Output

Исполнитель должен:

1. ✅ Уточнить 14 неиспользуемых frontend компонентов
2. ✅ Проверить `backend/` корневую папку
3. ✅ Исправить wildcards в `$FilesToCopy`
4. ✅ Добавить agents полностью
5. ✅ Добавить функцию `Test-AuditCompliance`
6. ✅ Обновить `migrate_project.ps1` (версия 2)
7. ✅ Создать отчёт `report_20251118_migration_fixes.md`

---

## Constraints

- **Не запускать миграцию** до исправлений
- **Протестировать с -DryRun** после исправлений
- **Сравнить** с результатами аудита (189 backend, 142 frontend)

---

## Acceptance Criteria

- [ ] Список 14 неиспользуемых компонентов получен
- [ ] `backend/` корневая папка проверена (дубликат или нет)
- [ ] Wildcards исправлены (точные пути)
- [ ] Agents копируются полностью (3 папки)
- [ ] Функция `Test-AuditCompliance` добавлена
- [ ] `migrate_project.ps1` обновлён (v2)
- [ ] DryRun тест пройден
- [ ] Отчёт сохранён

**Deadline:** 2025-11-18 (сегодня, 30 минут)

---

**Приоритет:** P0 (критичный — блокирует миграцию)

**Сложность:** Medium (30-40 минут доработки)

