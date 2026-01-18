# Руководство пользователя

**Версия:** 1.0
**Дата:** 27 ноября 2025
**Аудитория:** Разработчики, аналитики, пользователи системы

---

## Содержание

1. [Установка](#установка)
2. [Запуск](#запуск)
3. [Основные сценарии](#основные-сценарии)
4. [API документация](#api-документация)
5. [Тестирование](#тестирование)
6. [Troubleshooting](#troubleshooting)

---

## Установка

### Требования

- **Python:** 3.11+
- **Node.js:** 18+
- **PostgreSQL:** 14+
- **Neo4j:** 5+ (опционально)
- **Docker:** для Neo4j (опционально)

### Шаг 1: Клонирование репозитория

```bash
git clone https://github.com/user/disser2.git
cd disser2
```

### Шаг 2: Установка Backend зависимостей

```bash
cd disser
pip install -r requirements.txt
```

Основные зависимости:
- FastAPI >= 0.104.1
- SQLAlchemy для работы с БД
- Neo4j >= 5.14.0 для графовой БД
- openpyxl >= 3.1.2 для работы с Excel
- pandas >= 2.1.4 для обработки данных

### Шаг 3: Установка Frontend зависимостей

```bash
cd disser/frontend
npm install
```

### Шаг 4: Настройка баз данных

#### PostgreSQL

```bash
# Linux/Mac
createdb disser_db

# Windows (если psql в PATH)
psql -U postgres -c "CREATE DATABASE disser_db;"

# Проверить
psql -d disser_db -c "\dt"
```

#### Neo4j (опционально, для полной функциональности)

**Вариант 1: Docker**

```bash
docker run -d \
  --name neo4j-krt \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest

# Проверить
docker logs neo4j-krt | grep "Started"

# Открыть браузер
open http://localhost:7474
```

**Вариант 2: Локальная установка**

```bash
# Скачать: https://neo4j.com/download/
# Установить и запустить
neo4j start
```

### Шаг 5: Переменные окружения

Создать файл `.env` в корне проекта (опционально):

```env
# Backend
DATABASE_URL=postgresql://user:password@localhost:5432/disser_db
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Frontend
REACT_APP_API_URL=http://localhost:8000
```

---

## Запуск

### Запуск Backend

```bash
cd disser

# Вариант 1: Прямой запуск
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# Вариант 2: Через скрипт
python run_backend.py
```

**Вывод должен содержать:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Запуск Frontend

```bash
cd disser/frontend

# Вариант 1: Режим разработки
npm run dev

# Вариант 2: Production build
npm run build
npm start
```

**Вывод должен содержать:**
```
VITE v5.x.x  ready in 234 ms

➜  Local:   http://localhost:3000/
```

### Открыть приложение

```
Frontend: http://localhost:3000
Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs
Neo4j Browser: http://localhost:7474 (если запущен)
```

### Запуск всего (одной командой)

```bash
cd disser
chmod +x start.sh  # только Linux/Mac
./start.sh

# Windows
start cmd /k "cd disser && python -m uvicorn backend.main:app --reload"
start cmd /k "cd disser/frontend && npm run dev"
```

---

## Основные сценарии

### Сценарий 1: Оптимизация баланса застройки

**Цель:** Найти оптимальное распределение площадей (жилая, коммерческая, парковки)

**Шаги:**

1. Открыть браузер: http://localhost:3000
2. Перейти на страницу **"Оптимизация баланса"** (слева в меню)
3. Заполнить параметры проекта:
   - **Площадь участка:** 2.28 га (по умолчанию)
   - **Население:** 5000 чел (количество будущих жителей)
   - **Плотность застройки:** 2.5 (среднее количество этажей)
   - **Доля жилого:** 80% (можно настроить)
   - **Доля нежилого:** 15% (коммерческое помещение)
   - **Использовать финмодель:** ✓ (включить)

4. Нажать кнопку **"Оптимизировать"**
5. Ожидать результата (2-5 сек)

**Результаты:**

Вы увидите два сценария:

**Базовый:**
- NPV: 2.74 млрд ₽
- F_соц (социальный эффект): 0.87
- Жилая площадь: 90,000 м²
- Парковки: 456 мест

**Оптимизированный:**
- NPV: 2.89 млрд ₽ (+150 млн)
- F_соц: 0.92 (+0.05)
- Рекомендации по улучшению

**Экспорт результатов:**
- Кнопка **"Скачать Excel"** - таблица со всеми показателями
- Кнопка **"Сформировать PDF"** - отчет для презентации

---

### Сценарий 2: Просмотр финансовой модели

**Цель:** Изучить финансовые показатели проекта

**Шаги:**

1. Перейти на страницу **"Финансовая модель"** в меню
2. Просмотреть **KPI (Key Performance Indicators):**
   - **NPV** (Net Present Value): 2.74 млрд ₽ - текущая стоимость проекта
   - **IRR** (Internal Rate of Return): 2.57% - внутренняя норма доходности
   - **LLCR** (Loan Life Coverage Ratio): 1.201 - покрытие кредита
   - **Net Profit** (Чистая прибыль): 5.87 млрд ₽ - прибыль после всех затрат

3. Просмотреть **графики:**
   - **Revenue vs CAPEX:** доход vs капитальные затраты по периодам
   - **Cash Flow:** денежный поток по кварталам (97 периодов)

4. Проверить **точность модели:**
   - Кнопка **"Проверить точность"**
   - Откроется Modal с результатами валидации
   - Показывает ошибку в %: max_error = 0.91%
   - Все секции должны быть зелеными (passed)

---

### Сценарий 3: Просмотр онтологии МАИ

**Цель:** Изучить иерархию критериев оценки проекта

**Шаги:**

1. Открыть **API документацию:** http://localhost:8000/docs (Swagger UI)
2. Найти секцию **"/ontology"**
3. Нажать **GET /api/ontology/criteria** и кнопку **"Try it out"**
4. Нажать **"Execute"**
5. Просмотреть JSON ответ с иерархией

**Структура критериев:**

```
Инвестиционная привлекательность (вес = 1.0)
├── Местоположение (25%)
│   ├── Расстояние от МКАД
│   ├── Расстояние от центра
│   └── Транспортная доступность
├── Инфраструктура (20%)
├── Экономика (30%)
├── Нормативы (15%)
└── Окружение (10%)
```

**Другие полезные endpoints:**

```bash
# Проверить доступность Neo4j
curl http://localhost:8000/api/ontology/health

# Инициализировать онтологию
curl -X POST http://localhost:8000/api/ontology/initialize

# Получить веса
curl http://localhost:8000/api/ontology/weights
```

---

## API документация

### Swagger UI

Интерактивная документация доступна по адресу:
```
http://localhost:8000/docs
```

Здесь можно:
- Просмотреть все endpoints
- Посмотреть параметры запроса/ответа
- Протестировать API прямо в браузере

### Основные endpoints

#### 1. Оптимизация

```bash
curl -X POST http://localhost:8000/api/optimizer/balance \
  -H "Content-Type: application/json" \
  -d '{
    "area_ha": 2.28,
    "population": 5000,
    "density": 2.5,
    "use_financial_model": true
  }'
```

#### 2. Финансовая модель

```bash
# KPI
curl http://localhost:8000/api/fm/kpi

# Валидация
curl http://localhost:8000/api/fm/validate

# Полная модель
curl http://localhost:8000/api/fm/full
```

#### 3. Онтология

```bash
# Критерии
curl http://localhost:8000/api/ontology/criteria

# Веса
curl http://localhost:8000/api/ontology/weights

# Здоровье
curl http://localhost:8000/api/ontology/health
```

#### 4. ТЭП

```bash
curl -X POST http://localhost:8000/api/tep/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "area_ha": 2.28,
    "population": 5000,
    "density": 2.5
  }'
```

---

## Тестирование

### Запуск всех тестов

```bash
cd disser
python -m pytest backend/tests/ -v --tb=short
```

**Результат:** 118+ тестов должны пройти успешно

### Запуск конкретных тестов

```bash
# Только онтология
python -m pytest backend/tests/test_ontology.py -v

# Только финмодель
python -m pytest backend/tests/test_financial_model_loader.py -v

# Только E2E тесты
python -m pytest backend/tests/test_e2e_financial_model.py -v

# С покрытием
python -m pytest backend/tests/ --cov=backend --cov-report=html
```

### Проверка отдельного модуля

```bash
# Проверить импорты
python -c "from backend.modules.ontology import KRTOntology; print('OK')"

# Проверить API
python -c "from backend.main import app; print(f'Routes: {len(app.routes)}')"
```

---

## Troubleshooting

### Backend не запускается

**Ошибка:** `Port 8000 already in use`

**Решение:**
```bash
# Найти процесс на порту 8000
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Убить процесс
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows

# Или использовать другой порт
python -m uvicorn backend.main:app --port 8001
```

---

### Frontend не запускается

**Ошибка:** `Port 3000 already in use`

**Решение:**
```bash
# Способ 1: Другой порт
npm run dev -- --port 3001

# Способ 2: Убить процесс
lsof -i :3000 | grep node | awk '{print $2}' | xargs kill -9
```

---

### PostgreSQL недоступна

**Ошибка:** `psycopg2.OperationalError: could not connect to server`

**Решение:**
```bash
# Linux/Mac - проверить статус
pg_ctl -D /usr/local/var/postgres status

# Запустить
pg_ctl -D /usr/local/var/postgres start

# Windows - через Services или GUI installer
```

---

### Neo4j недоступна

**Ошибка:** `Neo4j not available` (это не критично)

**Решение:**

Система работает в fallback режиме. Для полной функциональности:

```bash
# Запустить Docker
docker start neo4j-krt

# Или локальный Neo4j
neo4j start

# Проверить
curl http://localhost:7474
```

---

### Тесты падают

**Ошибка:** `FAILED backend/tests/test_*.py`

**Решение:**

1. Проверить зависимости:
```bash
pip install -r requirements.txt --upgrade
```

2. Проверить БД:
```bash
# PostgreSQL запущена?
pg_ctl status

# Neo4j запущена? (опционально)
docker ps | grep neo4j
```

3. Очистить кэш:
```bash
rm -rf .pytest_cache
rm -rf disser/__pycache__
python -m pytest backend/tests/ -v --tb=short
```

---

### Медленная оптимизация

**Проблема:** Оптимизация работает дольше 10 сек

**Решение:**

1. Выключить финмодель (временно):
   - На странице оптимизации снять галку "Использовать финмодель"

2. Уменьшить параметры:
   - Меньше населения: 1000 вместо 5000
   - Меньше площади: 1 га вместо 2.28

3. Проверить производительность:
   - Смотреть вкладку Network в DevTools (Browser)
   - Смотреть логи Backend (консоль)

---

### Ошибка валидации финмодели

**Ошибка:** `ValueError: could not convert string to float`

**Решение:**

Это нормально - система пропускает нечисловые ячейки. Если много таких ошибок:

1. Проверить файл Excel: `Финмодель JOIS.xlsx`
2. Убедиться, что структура не изменилась

---

## Контакты и поддержка

- **Документация:** `/docs` папка
- **API Docs:** http://localhost:8000/docs
- **GitHub Issues:** для обсуждения проблем
- **Email:** для критичных вопросов

---

## Что дальше?

1. **Изучить архитектуру:** см. `/docs/architecture/`
2. **Запустить демо:** см. `/docs/DEMO_SCENARIO.md`
3. **Внесть улучшения:** см. README.md в корне

---

**Версия документа:** 1.0
**Последнее обновление:** 27 ноября 2025

