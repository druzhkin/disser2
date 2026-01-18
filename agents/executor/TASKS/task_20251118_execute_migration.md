# Task: Выполнить миграцию проекта

**ID:** task_20251118_execute_migration  
**Дата:** 2025-11-18  
**Архитектор:** Architect Agent  
**Исполнитель:** Executor Agent  
**Приоритет:** HIGH  
**Сложность:** Medium (30 минут)

---

## Контекст

Проект `disser/` загрязнён:
- 302 MB общий размер
- 79% мусора (cache, node_modules)
- 1500+ файлов (только 456 рабочих)

Аудит завершён. Скрипт миграции готов.

---

## Цель

Мигрировать проект в чистую папку `disser2/` (63 MB, 456 файлов).

---

## Входные данные

1. `migrate_project.ps1` — скрипт миграции
2. `PROJECT_AUDIT_REPORT.md` — аудит (189 backend + 142 frontend)
3. `MIGRATION_PLAN.md` — план

---

## Технические требования

### 1. Pre-flight проверка

```powershell
# Проверить что скрипт существует
Test-Path migrate_project.ps1

# Проверить что аудит на месте
Test-Path PROJECT_AUDIT_REPORT.md

# Проверить что disser2/ не существует
-not (Test-Path C:\Users\rodina-adm\Documents\dev\disser2)
```

### 2. Dry run (тест без копирования)

```powershell
.\migrate_project.ps1 -DryRun
```

**Ожидаемый вывод:**
- Проверка prerequisites: PASS
- Verify file list: ~456 файлов
- Dry run simulation: OK
- Без фактического копирования

### 3. Live миграция

```powershell
.\migrate_project.ps1 -NoRestore:$false
```

**Что выполнит:**
- STEP 1: Prerequisites (проверка исходников)
- STEP 2: Copy Files (456 файлов)
- STEP 3: Create Configs (.cursorignore, .gitignore, .cursorrules)
- STEP 4: Verify Migration (8 проверок)
- STEP 4.5: Audit Compliance (189 backend, 142 frontend)
- STEP 5: Restore Dependencies (pip + npm)
- STEP 6: Generate Report (MIGRATION_REPORT.md)

### 4. Post-migration проверка

```powershell
cd C:\Users\rodina-adm\Documents\dev\disser2

# Backend
python -c "from disser.backend.main import app; print('Backend OK')"

# Frontend
cd disser\frontend
npm list --depth=0 | Select-Object -First 10

# Size check
Get-ChildItem -Recurse | Measure-Object -Property Length -Sum
# Expected: ~270 MB (63 MB code + 205 MB node_modules)
```

---

## Критерии приёмки

### Обязательно (блокирующие):

✅ **1. Audit Compliance**
- Backend: 189±10 файлов `.py`
- Frontend: 142-156 файлов `.tsx/.ts`
- Agents: 40+ файлов `.md`

✅ **2. Integrity Check**
- Backend main.py существует
- Frontend src/ существует
- requirements.txt существует
- package.json существует
- .cursorignore создан
- PROJECT_MEMORY.md скопирован

✅ **3. Size Reduction**
- Размер ≤ 270 MB (после npm install)
- Без .mypy_cache, __pycache__, cursor_backup_*

### Желательно (некритично):

- Тесты backend запускаются (pytest)
- Frontend dev server стартует (npm run dev)
- MIGRATION_REPORT.md сгенерирован

---

## Порядок выполнения

### Шаг 1: Backup текущего проекта (опционально)

```powershell
# Если нужна страховка (занимает 5 минут)
Compress-Archive -Path C:\Users\rodina-adm\Documents\dev\disser `
                 -DestinationPath C:\Users\rodina-adm\Documents\dev\disser_backup_20251118.zip
```

**Пропустить если:** Git commit актуален.

### Шаг 2: Dry run

```powershell
cd C:\Users\rodina-adm\Documents\dev\disser
.\migrate_project.ps1 -DryRun
```

**Проверить вывод:** должно быть ~456 файлов.

### Шаг 3: Live миграция

```powershell
.\migrate_project.ps1 -NoRestore:$false
```

**Ожидать:** 5-10 минут (копирование + npm install).

### Шаг 4: Верификация

```powershell
cd C:\Users\rodina-adm\Documents\dev\disser2

# Test 1: Backend import
python -c "from disser.backend.main import app; print('OK')"

# Test 2: Frontend packages
cd disser\frontend && npm list react --depth=0

# Test 3: Size check
cd ..\..
(Get-ChildItem -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
# Expected: ~270 MB
```

### Шаг 5: Отчёт

Прочитать `disser2/MIGRATION_REPORT.md`.

Убедиться:
- Files copied: ~456
- Verification passed: 8/8
- Status: SUCCESS

---

## Обработка ошибок

### Ошибка 1: "Backend files: X (expected 189±10)"

**Причина:** Неполное копирование backend.

**Решение:**
```powershell
# Проверить что disser/backend/ существует в источнике
Test-Path C:\Users\rodina-adm\Documents\dev\disser\disser\backend
# Если нет — проблема в исходнике (вернуться к Архитектору)
```

### Ошибка 2: "npm install" failed

**Причина:** Нет интернета или повреждён package-lock.json.

**Решение:**
```powershell
# Вручную установить npm
cd disser2\disser\frontend
npm ci  # используй ci вместо install для точных версий
```

### Ошибка 3: "Target already exists"

**Причина:** disser2/ уже есть.

**Решение:**
```powershell
# Скрипт сам спросит: "Overwrite? (yes/no)"
# Ответить: yes
# Или удалить вручную:
Remove-Item C:\Users\rodina-adm\Documents\dev\disser2 -Recurse -Force
```

---

## Результат

### Файлы для передачи Архитектору:

1. `disser2/MIGRATION_REPORT.md` — отчёт о миграции
2. Вывод dry run (текст)
3. Вывод live run (текст)
4. Результаты верификации (backend import, npm list, size)

### Формат отчёта:

```markdown
# Execution Report: Migration

## Summary
- Dry run: PASS/FAIL
- Live migration: PASS/FAIL
- Files copied: X
- Size: Y MB
- Verification: Z/8 passed

## Tests
1. Backend import: PASS ✅
2. Frontend npm: PASS ✅
3. Size check: PASS ✅

## Issues
(если были)

## Next Steps
- Открыть disser2/ в Cursor
- Проверить индексацию (~800 файлов вместо 1500)
- Запустить backend/frontend
```

---

## Ограничения

- ❌ НЕ запускать тесты (pytest) автоматически
- ❌ НЕ модифицировать migrate_project.ps1 (уже проверен)
- ❌ НЕ копировать вручную (только через скрипт)
- ✅ Если dry run FAIL → остановиться, вернуть Архитектору

---

## Критические точки

1. **Audit Compliance Check** (строка 472-529 в migrate_project.ps1)
   - Если провалится → rollback автоматический
   - Если rollback → сообщить Архитектору

2. **npm install** (может занять 5-7 минут)
   - Не прерывать процесс
   - Если ошибка → запустить вручную

3. **Backend import test**
   - Если fail → проблема с путями импорта
   - Проверить что `disser/backend/__init__.py` существует

---

## Timeline

| Этап | Время |
|------|-------|
| Dry run | 1 мин |
| Live migration (copy) | 3 мин |
| npm install (root) | 1 мин |
| npm install (frontend) | 5 мин |
| Verification | 2 мин |
| **ИТОГО** | **12 минут** |

---

## Checklist

- [ ] Pre-flight: скрипт, аудит, disser2/ не существует
- [ ] Dry run выполнен (PASS)
- [ ] Live migration выполнена (PASS)
- [ ] Audit compliance: 189 backend, 142 frontend (PASS)
- [ ] Integrity: 8/8 checks (PASS)
- [ ] Backend import работает
- [ ] Frontend npm packages установлены
- [ ] Size ≤ 270 MB
- [ ] MIGRATION_REPORT.md сгенерирован
- [ ] Отчёт для Архитектора подготовлен

---

**READY TO EXECUTE**



