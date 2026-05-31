# БЫСТРЫЙ СТАРТ - КРТ Оптимизация

## Запуск проекта (5 минут)

### 1. Backend (терминал 1)

```bash
cd C:\Users\rodina-adm\Documents\dev\disser2\disser
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload
```

**Статус:** http://localhost:8001/docs

---

### 2. Frontend (терминал 2)

```bash
cd C:\Users\rodina-adm\Documents\dev\disser2\disser\frontend
npm run dev
```

**Статус:** http://localhost:5174

---

## Использование

### Оптимизация площадей

1. Открой: http://localhost:5174/balance-optimization
2. Введи параметры:
   - Площадь участка: 12.5 га
   - Плотность застройки: 2.5 тыс/га
   - Количество жителей: 6250
   - Доля нежилого: 0.15
3. Нажми "Запустить оптимизацию"
4. Жди 1-2 секунды
5. Результат: **F_social +51.8%** 🎉

---

### Экспорт результатов

**Excel:**
```
http://localhost:8001/api/export/excel?land_area_ga=12.5&density=2.5&population=6250&non_residential_ratio=0.15
```

**PDF:** (требует `pip install matplotlib reportlab`)
```
http://localhost:8001/api/export/pdf?land_area_ga=12.5&density=2.5&population=6250&non_residential_ratio=0.15
```

---

## Ключевые результаты

### Улучшения площадей:
- 📚 Образование: +384%
- 🏥 Медицина: +640%
- ⚽ Спорт: +192%
- 🏪 Розница: +9.6%
- 💼 Работа: +17%

### Социальный эффект:
- F_social: 0.5576 → 0.8467
- Улучшение: **+51.8%**
- Итераций: 25-36
- Время: 1-2 сек

---

## API Swagger

**Документация:** http://localhost:8001/docs

**Endpoints:**
- `POST /api/optimizer/balance` - оптимизация
- `GET /api/export/excel` - экспорт Excel
- `GET /api/export/pdf` - экспорт PDF
- `GET /api/fm/kpi` - финансовая модель (временно отключена)

---

## Проблемы?

### Backend не запускается
```bash
pip install -r requirements.txt
cd backend
npx prisma generate
```

### Frontend не запускается
```bash
cd frontend
rm -rf node_modules
npm install
```

### CORS ошибка
- Проверь что Backend на порту 8001
- Проверь что Frontend на порту 5174
- Ctrl+Shift+R (жесткое обновление браузера)

---

## Документация

- **DEVELOPER_GUIDE.md** - полное руководство разработчика (1240 строк)
- **OPTIMIZATION_GUIDE.md** - теория и алгоритмы (900 строк)
- **FINAL_STATUS_20260126.md** - итоговый статус проекта

---

## Статус проекта

✅ Оптимизация работает (+51.8%)
✅ Excel экспорт работает
⚠ PDF экспорт требует установки библиотек
⚠ Финансовая модель временно отключена

**Готов к демонстрации и защите диссертации!**

