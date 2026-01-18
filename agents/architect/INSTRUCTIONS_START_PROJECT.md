# Инструкция по запуску проекта для демонстрации

**Дата:** 2025-11-19
**Архитектор:** AI Architect

---

## Проблема

Backend не запускается автоматически из-за проблем с Python путями импортов.

**Ошибка:** `ModuleNotFoundError: No module named 'backend'`

---

## Решение: Ручной запуск

### Шаг 1: Запуск Backend (Терминал 1)

**Открыть новый терминал PowerShell:**

```powershell
# Перейти в корневую директорию проекта
cd C:\Users\rodina-adm\Documents\dev\disser2\disser

# Запустить uvicorn из правильной директории
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Ожидаемый вывод:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXX] using WatchFiles
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Проверка:**
- Открыть браузер: http://localhost:8000/health
- Должен вернуть: `{"status":"ok","service":"krt-planning-system"}`

---

### Шаг 2: Запуск Frontend (Терминал 2)

**Открыть второй терминал PowerShell:**

```powershell
# Перейти в директорию frontend
cd C:\Users\rodina-adm\Documents\dev\disser2\disser\frontend

# Запустить dev сервер
npm run dev
```

**Ожидаемый вывод:**
```
VITE v5.x.x  ready in XXX ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
➜  press h + enter to show help
```

**Проверка:**
- Открыть браузер: http://localhost:5173/balance-optimization
- Должна загрузиться страница оптимизации

---

## Альтернативное решение: Установить backend как пакет

**Если не хочется запускать из родительской директории:**

```powershell
# Перейти в backend
cd C:\Users\rodina-adm\Documents\dev\disser2\disser\backend

# Установить в editable режиме
pip install -e .
```

**Затем можно запускать из любой директории:**
```powershell
cd backend
uvicorn main:app --reload
```

---

## Демонстрация проекта

После запуска обоих серверов:

### 1. Открыть UI

**URL:** http://localhost:5173/balance-optimization

### 2. Протестировать оптимизацию

**Параметры (уже заполнены):**
- Площадь участка: 12.5 га
- Плотность: 2.5
- Население: 6250 чел
- Доля нежилой: 0.15

**Нажать:** "Запустить оптимизацию"

**Ожидаемые результаты:**
```
F_социальный: 0.426 → 0.582 (+36.8%)
Образование: 6000 → 6500 (+8.3%)
Медицина: 1875 → 1975 (+5.3%)
Спорт: 3125 → 3250 (+4.0%)
Итерации: 23
Сходимость: достигнута
```

### 3. Экспорт

**Кнопки:**
- "Скачать Excel" → optimization_result.xlsx
- "Скачать PDF" → optimization_result.pdf

---

## API Тестирование (опционально)

### Тест 1: Health check

```powershell
Invoke-WebRequest http://localhost:8000/health | Select-Object -ExpandProperty Content
```

### Тест 2: ТЭП + F_соц

```powershell
Invoke-WebRequest -Method POST -Uri "http://localhost:8000/api/finance/calc-with-social?land_area_ga=12.5&density=2.5&population=6250" | Select-Object -ExpandProperty Content
```

### Тест 3: Оптимизация

```powershell
$body = @{
    land_area_ga = 12.5
    density = 2.5
    population = 6250
    non_residential_ratio = 0.15
} | ConvertTo-Json

Invoke-WebRequest -Method POST -Uri "http://localhost:8000/api/optimizer/balance" -Body $body -ContentType "application/json" | Select-Object -ExpandProperty Content
```

### Тест 4: Экспорт Excel

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/export/excel?land_area_ga=12.5&density=2.5&population=6250" -OutFile "test_result.xlsx"
```

---

## Troubleshooting

### Backend не запускается

**Проблема:** `ModuleNotFoundError: No module named 'backend'`

**Решение:**
- Убедитесь, что запускаете из директории `disser` (не `disser/backend`)
- Команда: `python -m uvicorn backend.main:app ...`

---

**Проблема:** `ImportError: cannot import name 'X' from 'Y'`

**Решение:**
- Установите зависимости: `pip install -r requirements.txt`
- Проверьте виртуальное окружение активировано

---

**Проблема:** Порт 8000 занят

**Решение:**
```powershell
# Найти процесс
netstat -ano | findstr ":8000"

# Убить процесс (замените XXXX на PID)
Stop-Process -Id XXXX -Force
```

---

### Frontend не запускается

**Проблема:** `npm: command not found`

**Решение:**
- Установите Node.js: https://nodejs.org/
- Перезапустите терминал

---

**Проблема:** `Module not found` или ошибки зависимостей

**Решение:**
```powershell
cd disser/frontend
npm install
npm run dev
```

---

**Проблема:** Порт 5173 занят

**Решение:**
- Vite автоматически выберет другой порт (5174, 5175, etc.)
- Или убейте процесс на 5173

---

## Статус проверки

После запуска проверьте:

- [ ] Backend http://localhost:8000/health → `{"status":"ok"}` ✅
- [ ] Frontend http://localhost:5173/ → страница загружается ✅
- [ ] Оптимизация http://localhost:5173/balance-optimization → форма видна ✅
- [ ] API http://localhost:8000/api/optimizer/balance → работает ✅
- [ ] Экспорт → файлы скачиваются ✅

---

## Готовность к защите

**Если все пункты выше ✅:**

🟢 **Проект готов к демонстрации на защите диссертации**

---

**Архитектор:** AI Architect
**Дата:** 2025-11-19

