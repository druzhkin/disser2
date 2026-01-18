# Task 2025-11-18: Добавить Neo4j Driver в зависимости

## Summary

Добавить `neo4j` пакет в `requirements.txt` для поддержки подключения к Neo4j в задаче 1.2. Без этого пакета `neo4j_loader.py` не сможет работать с реальной БД.

## Analysis

### Проблема

В отчете 1.1 создан `backend/modules/ontology/neo4j_loader.py`, но:
- Пакет `neo4j` отсутствует в `requirements.txt`
- Импорт `from neo4j import GraphDatabase` будет падать при реальном режиме
- Задача 1.2 требует реального подключения для Cypher-запросов

### Почему критично

Без `neo4j` драйвера невозможно:
- Выполнять Cypher-запросы
- Тестировать реальное подключение
- Загружать иерархию в Neo4j

## Actions

### 1. Добавить `neo4j` в `requirements.txt`

Добавить строку:
```
neo4j>=5.14.0
```

**Обоснование версии:**
- `>=5.14.0` — стабильная версия с поддержкой Python 3.10+
- Совместима с Neo4j 5.x

### 2. Проверить конфликты зависимостей

Убедиться, что `neo4j` не конфликтует с текущими пакетами:
- `fastapi`
- `pydantic`
- `scipy`
- `rdflib`

### 3. Обновить `requirements-dev.txt` (если есть)

Если есть `requirements-dev.txt`, добавить туда же для dev-окружения.

### 4. Документировать в `backend/docs/DEPENDENCIES.md`

Создать или обновить файл с описанием:
- Зачем нужен `neo4j`
- Какая версия требуется
- Как настроить Neo4j локально (Docker команда)

**Пример Docker команды:**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5.14
```

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251118_neo4j_dependency.md`

**В отчёте должны быть:**

1. ✅ `neo4j>=5.14.0` добавлен в `requirements.txt`
2. ✅ Проверка конфликтов (нет конфликтов)
3. ✅ Документация в `DEPENDENCIES.md`
4. ✅ Docker команда для локального запуска Neo4j
5. ✅ Инструкция по настройке env-переменных

---

## Constraints

- **Max files:** 2 файла (`requirements.txt`, `DEPENDENCIES.md`)
- **No installation:** Не устанавливать пакеты автоматически
- **No Docker run:** Не запускать Docker контейнеры

---

## Acceptance Criteria

- [ ] `neo4j>=5.14.0` в `requirements.txt`
- [ ] `DEPENDENCIES.md` создан с инструкциями
- [ ] Docker команда для Neo4j задокументирована
- [ ] Env-переменные описаны (NEO4J_URI, NEO4J_PASSWORD)
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-18 (сегодня, перед задачей 1.2)

---

**Приоритет:** P0 (блокирует задачу 1.2)
