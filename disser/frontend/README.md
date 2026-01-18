# Frontend: Система планирования КРТ

React + TypeScript SPA для расчёта финансовых показателей комплексного развития территорий.

## 🚀 Быстрый старт

### Требования
- Node.js 18+
- npm или yarn

### Установка
```bash
cd frontend
npm install
```

### Запуск в режиме разработки
```bash
npm run dev
```

Приложение будет доступно на `http://localhost:5173`

### Сборка для продакшена
```bash
npm run build
npm run preview
```

## 🔧 Архитектура

### Технологии
- **Vite** - сборщик
- **React 18** + **TypeScript** - фреймворк
- **Tailwind CSS** + **shadcn/ui** - стилизация
- **React Hook Form** + **Zod** - формы и валидация
- **Zustand** - управление состоянием
- **React Router v6** - навигация
- **Recharts** - графики
- **Axios** - HTTP-клиент

### Структура папок
```
frontend/src/
├── api/              # API клиент и типы
├── components/       # Переиспользуемые компоненты
│   ├── charts/       # Графики (Revenue, Capex, FCF)
│   ├── forms/        # Формы ввода данных
│   ├── layout/       # Layout компоненты
│   └── ui/           # UI компоненты (shadcn)
├── pages/            # Страницы приложения
├── routes/           # Роутинг
├── store/            # Zustand store
├── lib/              # Утилиты
└── ...
```

## 📋 Навигация

| Путь | Компонент | Описание |
|------|-----------|----------|
| `/` | Dashboard | Главная, последние KPI |
| `/project/input` | ProjectInput | Формы ввода данных |
| `/project/results` | Results | Результаты расчёта |
| `/projects` | Projects | Список сохранённых проектов |

## 🔒 Immutable core (do not modify)

Эти файлы считаются завершёнными и не подлежат изменению:
- `src/services/contracts.ts` - единые интерфейсы API
- `src/services/api.ts` - HTTP-клиент с логированием
- `src/app/store/projectStore.ts` - Zustand store проекта
- `src/components/layout/LogConsole.tsx` - панель логов

## 🧪 Тестирование

### Backend API
Убедитесь, что backend запущен:
```bash
cd ..
python main.py  # FastAPI сервер на :8000
```

### Сценарий проверки
1. Откройте `http://localhost:5173`
2. Перейдите "Создать новый проект"
3. Заполните вкладку "Участок":
   - Название: "Южный порт"
   - Адрес: "г. Москва, Южнопортовая, д. 21"
   - Кадастровый номер: "77:04:0003006:5823"
   - Площадь: 8.4 га
   - Плотность: 30,000 м²/га
4. Нажмите "Рассчитать"
5. Проверьте результаты:
   - NPV: ~2.7 млрд ₽
   - IRR: ~16.4%
   - Payback: 6 кварталов
   - ROI: ~66%

## 🎨 UI/UX особенности

### Дизайн система
- **Цвета**: Синий (#2563eb) основной, зелёный для положительных значений
- **Шрифты**: Inter/Roboto, размеры от 12px до 32px
- **Отступы**: 8px система (8, 16, 24, 32, 48, 64px)
- **Закругления**: 6px для форм, 8px для карточек

### Адаптивность
- **Mobile**: 320px - 767px
- **Tablet**: 768px - 1199px
- **Desktop**: 1200px+

### Формы
- **Валидация**: В реальном времени с подсветкой ошибок
- **Маски**: Для чисел, валют, процентов
- **Сохранение**: Автосохранение черновика в localStorage

## 🔌 API интеграция

### Backend endpoint
```
POST /api/finance/calc
```

### Формат запроса
```typescript
{
  site: {
    name: string,
    area_ga: number,
    density_m2_per_ga: number,
    // ...
  },
  mix: { /* структура */ },
  price: { /* цены */ },
  cost: { /* затраты */ },
  calendar: { /* профили */ },
  finance: { /* ставки */ }
}
```

### Формат ответа
```typescript
{
  periodicity: "quarter",
  horizon_periods: 20,
  areas: { gfa_total, res_total, ... },
  streams: {
    revenue: number[],
    capex: number[],
    opex: number[],
    tax: number[],
    fcf: number[]
  },
  kpi: {
    npv: number,
    irr: number,
    payback_period: number,
    roi: number
  }
}
```

## 🛠 Разработка

### Добавление новой формы
1. Создайте компонент в `components/forms/`
2. Используйте React Hook Form + Zod
3. Добавьте вкладку в `ProjectInput.tsx`

### Добавление нового графика
1. Создайте компонент в `components/charts/`
2. Используйте Recharts
3. Добавьте вкладку в `Results.tsx`

### Стилизация
- Используйте Tailwind классы
- Для сложных компонентов добавляйте в `components/ui/`
- Соблюдайте дизайн-систему

## 📊 KPI показатели

| Показатель | Формула | Формат | Цвет |
|------------|---------|--------|------|
| NPV | Σ FCF/(1+r)^t | ₽ с разделителями | зелёный |
| IRR | Решение NPV=0 | % | синий |
| Payback | Первый период с кумулятивным FCF ≥ 0 | периоды | фиолетовый |
| ROI | (Revenue - Costs) / Costs | % | оранжевый |

## 🚀 Продакшн

### Оптимизации
- **Code splitting**: Автоматический через Vite
- **Bundle анализ**: `npm run build -- --mode analyze`
- **PWA**: Service Worker для кэширования

### Деплой
```bash
npm run build
# Загрузить dist/ на хостинг
```

## 🐛 Отладка

### Логи
- API запросы логируются в консоль
- Ошибки валидации показываются в формах
- Состояние хранилища доступно в Redux DevTools

### Common issues
- **Backend недоступен**: Проверьте `http://localhost:8000/health`
- **Формы не валидируются**: Проверьте Zod схемы
- **Графики не отображаются**: Проверьте данные в streams

## 📝 TODO

- [ ] Добавить остальные формы (Mix, Price, Cost, Calendar, Finance)
- [ ] Реализовать drag & drop для загрузки проектов
- [ ] Добавить экспорт в PDF
- [ ] Интеграция с картами для выбора участка
- [ ] Многоязычность (i18n)

---

**Версия**: 1.0.0
**Backend**: FastAPI
**Frontend**: React + TypeScript
