# DEVELOPER GUIDE - КРТ Оптимизация

## ОГЛАВЛЕНИЕ

1. [Общая архитектура](#общая-архитектура)
2. [Быстрый старт](#быстрый-старт)
3. [Структура проекта](#структура-проекта)
4. [Backend модули](#backend-модули)
5. [Frontend структура](#frontend-структура)
6. [База данных](#база-данных)
7. [API Reference](#api-reference)
8. [Критические моменты](#критические-моменты)
9. [Тестирование](#тестирование)
10. [Troubleshooting](#troubleshooting)

---

## ОБЩАЯ АРХИТЕКТУРА

### Назначение системы

Система предназначена для **оптимизации комплексного развития территорий (КРТ)** с учетом:
- **Финансовых показателей** (NPV, IRR, ROI, срок окупаемости)
- **Социальных эффектов** (доступность услуг, качество среды, устойчивость)
- **Градостроительных нормативов** (плотность, парковки, озеленение)

### Технологический стек

**Backend:**
- Python 3.11+
- FastAPI (REST API)
- Prisma (ORM для SQLite)
- NumPy (расчеты)
- openpyxl (работа с Excel)
- Neo4j (онтология, опционально)

**Frontend:**
- React 18 + TypeScript
- Vite (build tool)
- TanStack Query (data fetching)
- Recharts (визуализация)
- Shadcn UI (компоненты)

**Базы данных:**
- SQLite (основная БД)
- Neo4j (графовая БД для онтологии, опционально)

### Архитектура на высоком уровне

```
┌─────────────────────────────────────────────────────────────┐
│                         FRONTEND                             │
│  React SPA (localhost:5173)                                  │
│  - Ввод параметров проекта                                   │
│  - Визуализация результатов                                  │
│  - Экспорт отчетов (Excel/PDF)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP REST API
┌──────────────────────▼──────────────────────────────────────┐
│                      BACKEND API                             │
│  FastAPI (localhost:8001)                                    │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ /api/optimizer/balance  - Балансировочная оптимизация  ││
│  │ /api/optimizer/financial - Финансовая оптимизация      ││
│  │ /api/fm/*               - Финансовая модель            ││
│  │ /api/ontology/*         - Онтология КРТ                ││
│  │ /api/export/*           - Экспорт результатов          ││
│  └─────────────────────────────────────────────────────────┘│
└──────────────────────┬──────────────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
┌────────▼──────┐ ┌───▼────────┐ ┌─▼──────────────┐
│  TepCalculator│ │FinancialModel│ Neo4j (опционально)│
│  Расчет ТЭП   │ │ Excel→Python │ │  Онтология     │
│  по нормам    │ │ 200+ формул  │ │  + МАИ веса    │
└───────┬───────┘ └──────┬──────┘ └────────────────┘
        │                │
┌───────▼────────────────▼──────┐
│   BalanceOptimizer            │
│   Минимизация дисбаланса     │
│   (формулы 2.20-2.23)        │
└──────────────────────────────┘
```

---

## БЫСТРЫЙ СТАРТ

### Предварительные требования

```bash
# Python 3.11+
python --version

# Node.js 18+
node --version

# Git
git --version

# (Опционально) Neo4j Desktop
# Скачать: https://neo4j.com/download/
```

### Установка и запуск (5 минут)

**1. Клонирование и установка зависимостей:**

```bash
# Клонировать репозиторий
git clone https://github.com/druzhkin/disser2.git
cd disser2/disser

# Backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Инициализация БД
cd backend
npx prisma generate
npx prisma db push
cd ..

# Frontend
cd frontend
npm install
cd ..
```

**2. Запуск:**

```bash
# Терминал 1 - Backend
cd disser
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 --reload

# Терминал 2 - Frontend
cd disser/frontend
npm run dev
```

**3. Открыть браузер:**
- Frontend: http://localhost:5173
- Backend API Docs: http://localhost:8001/docs

---

## СТРУКТУРА ПРОЕКТА

```
disser2/
├── disser/
│   ├── backend/
│   │   ├── api/                    # REST API endpoints
│   │   │   ├── routes_optimizer.py      # /api/optimizer/*
│   │   │   ├── routes_financial_model.py # /api/fm/*
│   │   │   ├── routes_ontology.py       # /api/ontology/*
│   │   │   └── routes_export.py         # /api/export/*
│   │   │
│   │   ├── core/                   # Ядро системы
│   │   │   ├── neo4j_config.py          # Neo4j singleton
│   │   │   └── financial_model_validator.py  # Валидатор FM
│   │   │
│   │   ├── data/                   # Данные
│   │   │   ├── Финмодель JOIS.xlsx      # Исходная Excel модель
│   │   │   └── extracted_values.json    # Эталонные данные
│   │   │
│   │   ├── db/                     # База данных
│   │   │   ├── schema.prisma            # Prisma схема
│   │   │   └── index.ts                 # Prisma client
│   │   │
│   │   ├── models/                 # Бизнес-логика
│   │   │   ├── tep_calculator.py        # Расчет ТЭП
│   │   │   ├── reconstructed_financial_model.py  # FM Python
│   │   │   └── balance_optimizer.py     # Оптимизация
│   │   │
│   │   ├── modules/                # Модульные подсистемы
│   │   │   ├── social/                  # Социальные эффекты
│   │   │   │   ├── fsoc_calculator.py       # F_соц расчет
│   │   │   │   └── ahp_weights.py           # МАИ веса
│   │   │   ├── ontology/                # Онтология КРТ
│   │   │   │   ├── krt_ontology.py          # Структуры данных
│   │   │   │   └── neo4j_repository.py      # Neo4j persistence
│   │   │   └── optimizer/               # Оптимизаторы
│   │   │       ├── balance_optimizer_with_fm.py
│   │   │       └── financial_optimizer.py
│   │   │
│   │   ├── parsers/                # Парсинг Excel
│   │   │   ├── formula_parser_v3.py     # Excel → Python
│   │   │   ├── block_identifier.py      # Идентификация блоков
│   │   │   └── input_parameter_identifier.py  # Поиск входов
│   │   │
│   │   ├── tests/                  # Тесты
│   │   │   ├── test_*.py                # Unit/Integration тесты
│   │   │   └── conftest.py              # Pytest fixtures
│   │   │
│   │   └── main.py                 # FastAPI app entry point
│   │
│   └── frontend/
│       ├── src/
│       │   ├── api/                    # API клиент
│       │   │   ├── client.ts               # Axios config
│       │   │   └── types.ts                # TypeScript types
│       │   │
│       │   ├── components/             # UI компоненты
│       │   │   ├── ui/                     # Shadcn базовые
│       │   │   └── ResultsVisualization.tsx  # Графики
│       │   │
│       │   ├── pages/                  # Страницы
│       │   │   ├── BalanceOptimization/    # Балансировка
│       │   │   ├── FinancialModel/         # Финмодель
│       │   │   └── OptimizationResults/    # Результаты
│       │   │
│       │   ├── services/               # Бизнес-логика
│       │   │   └── api.ts                  # API methods
│       │   │
│       │   └── main.tsx                # React entry point
│       │
│       └── package.json
│
├── agents/                     # AI агенты (разработка)
│   ├── architect/                   # Архитектор
│   ├── executor/                    # Исполнитель
│   └── memory/                      # Система памяти
│
└── docs/                       # Документация
    ├── DEVELOPER_GUIDE.md           # Этот файл
    ├── USER_GUIDE.md                # Руководство пользователя
    └── ARCHITECTURE.md              # Архитектурные диаграммы
```

---

## BACKEND МОДУЛИ

### 1. TepCalculator - Расчет ТЭП

**Файл:** `backend/models/tep_calculator.py`

**Назначение:** Расчет технико-экономических показателей (ТЭП) на основе градостроительных нормативов.

**Ключевые методы:**

```python
class TepCalculator:
    def calculate_all_tep(
        self,
        land_area_ga: float,      # Площадь участка (га)
        density: float,           # Плотность населения (тыс/га)
        population: float,        # Население (чел)
        non_residential_ratio: float = 0.15  # Доля нежилого
    ) -> TepResults
```

**Что считает:**

1. **Жилье:**
   - Площадь жилого фонда: `population * 30 м²/чел` (норматив)
   - Число квартир: `жилая_площадь / 70 м²` (средняя)

2. **Нежилое:**
   - Площадь: `жилая_площадь * non_residential_ratio`
   - Включает: офисы, ритейл, МСП

3. **Социальная инфраструктура:**
   - Детсады: `60 мест / 1000 жителей`
   - Школы: `100 мест / 1000 жителей`
   - Поликлиники: `площадь = population * 0.3 м²/чел`

4. **Инженерия:**
   - Паркинги: `0.7 м/м на 1 квартиру` (норматив Москвы)
   - Озеленение: `12 м²/чел` (минимум)

**Критические моменты:**

- Все нормативы взяты из **СП 42.13330.2016** и **МГСНов**
- Проверка: `assert density > 0 and density <= 10` (реалистичные значения)
- Озеленение НЕ может быть < 12 м²/чел (законодательное ограничение)

**Пример использования:**

```python
from backend.models.tep_calculator import TepCalculator

calc = TepCalculator()
result = calc.calculate_all_tep(
    land_area_ga=12.5,
    density=2.5,
    population=6250,
    non_residential_ratio=0.15
)

print(result.residential_area)  # 187500.0 м²
print(result.kindergartens)     # 375 мест
```

---

### 2. Финансовая модель (FM)

**Файлы:**
- `backend/models/reconstructed_financial_model.py` - Основная логика
- `backend/parsers/formula_parser_v3.py` - Конвертер Excel→Python
- `backend/data/Финмодель JOIS.xlsx` - Исходная Excel модель

**Назначение:** Воссоздание финансовой модели из Excel в Python с точностью >99%.

#### Архитектура FM

```
Excel файл (200+ формул)
    ↓
FormulaParserV3 (regex + AST)
    ↓
Python код (eval-safe)
    ↓
Calculation Engine
    ↓
KPI (NPV, IRR, ROI, Payback)
```

#### Ключевые компоненты

**ReconstructedFinancialModel:**

```python
class ReconstructedFinancialModel:
    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.data = {}  # Все ячейки Excel
        self.structure = FINANCIAL_MODEL_STRUCTURE  # Метаданные

    def calculate_kpi(self, params: dict) -> dict:
        """
        Входные параметры:
        - land_area_ga, density, population, non_residential_ratio

        Выходные KPI:
        - npv: Чистая приведенная стоимость (млн руб)
        - irr: Внутренняя норма доходности (%)
        - roi: Рентабельность инвестиций (%)
        - payback_period: Срок окупаемости (мес)
        - revenue_total: Выручка (млн руб)
        - capex_total: CAPEX (млн руб)
        - profit: Прибыль (млн руб)
        """
```

**FormulaParserV3 - Критический компонент:**

```python
class FormulaParserV3:
    """
    Конвертирует Excel формулы в Python код

    Поддерживаемые функции:
    - SUM(range) → sum(get_range(start, end))
    - IRR(range) → npf.irr(values)
    - NPV(rate, range) → npf.npv(rate, values)
    - IF(cond, true, false) → (true if cond else false)
    - MIN, MAX, ROUND, ABS

    Операторы:
    - = → ==
    - <> → !=
    - ^ → **
    """

    def _convert_if(self, formula: str) -> str:
        """
        КРИТИЧНО: Правильная обработка вложенных IF

        Проблема: IF(A1=0, 1, IF(A2=0, 2, 3))
        Решение: Рекурсивный парсинг с балансировкой скобок
        """
```

**Пример конвертации:**

```
Excel: =IF(L379=0, 0, SUM(M379:CS379))
Python: (0 if get_cell('L379')==0 else sum(get_range('M379', 'CS379')))
```

**Критические моменты:**

1. **Двойной get_cell():**
   - Проблема: `get_cell('get_cell("A1")')`
   - Решение: Проверка в `_replace_cell_refs` перед оборачиванием

2. **NaN/Inf в JSON:**
   - Проблема: `math.inf` не валиден в JSON
   - Решение: `if math.isnan(val) or math.isinf(val): val = 0.0`

3. **Производительность:**
   - 200+ формул * 97 периодов = 19,400 вычислений
   - Кэширование: `@lru_cache` для get_cell()

**Валидация точности:**

```python
# backend/core/financial_model_validator.py
class FinancialModelValidator:
    def validate(self) -> bool:
        """
        Сравнивает Python модель с Excel

        Критерии:
        - КPI ошибка < 1%
        - Временные ряды ошибка < 2%
        - Критические блоки (CAPEX, Revenue) < 0.5%
        """

# Запуск валидации
python backend/core/financial_model_validator.py
```

---

### 3. BalanceOptimizer - Оптимизация баланса

**Файл:** `backend/modules/optimizer/balance_optimizer_with_fm.py`

**Назначение:** Минимизация дисбаланса между нормативными ТЭП и финансово оптимальными.

**Математическая модель (формулы 2.20-2.23):**

```
Целевая функция:
D_balance = α·D_tep + β·D_financial + γ·D_social → min

Где:
- D_tep = |ТЭП_факт - ТЭП_норматив| / ТЭП_норматив
- D_financial = |NPV_факт - NPV_оптимум| / NPV_оптимум
- D_social = |F_соц_факт - F_соц_оптимум| / F_соц_оптимум

Ограничения:
- density ∈ [1.0, 6.0]  # Плотность застройки
- non_residential_ratio ∈ [0.1, 0.3]  # Доля нежилого
- озеленение >= 12 м²/чел  # Законодательное
```

**Алгоритм:**

```python
from scipy.optimize import differential_evolution

def optimize(params):
    def objective(x):
        density, non_res_ratio = x

        # 1. Расчет ТЭП
        tep = TepCalculator().calculate_all_tep(...)

        # 2. Расчет финансовых KPI
        fm_kpi = FinancialModel().calculate_kpi(...)

        # 3. Расчет социального эффекта
        f_soc = FsocCalculator().calculate(...)

        # 4. Дисбаланс
        d_balance = alpha*d_tep + beta*d_financial + gamma*d_social

        return d_balance

    # Differential Evolution - глобальный поиск
    result = differential_evolution(
        objective,
        bounds=[(1.0, 6.0), (0.1, 0.3)],
        strategy='best1bin',
        maxiter=100,
        workers=-1  # Параллельно на всех ядрах
    )

    return result.x  # Оптимальные density, non_res_ratio
```

**Критические моменты:**

1. **Веса α, β, γ:**
   - Используются веса из МАИ (метод анализа иерархий)
   - Загружаются из Neo4j или дефолтные
   - α=0.4 (ТЭП), β=0.35 (финансы), γ=0.25 (социальные)

2. **Локальные минимумы:**
   - Differential Evolution - стохастический алгоритм
   - Запуск с разных стартовых точек
   - Проверка: `if result.success == False: raise OptimizationError`

3. **Производительность:**
   - ~100 итераций * 200 формул FM = 20,000 расчетов
   - Время: ~15-30 секунд на Core i5
   - Можно ускорить: кэширование FM результатов

---

### 4. Онтология КРТ (Neo4j)

**Файлы:**
- `backend/modules/ontology/krt_ontology.py` - Структуры данных
- `backend/modules/ontology/neo4j_repository.py` - Persistence
- `backend/core/neo4j_config.py` - Connection singleton

**Назначение:** Графовая база знаний для хранения иерархии критериев, отношений между понятиями и весов МАИ.

**Структура онтологии:**

```
КРТ (корень)
├── Критерий: Градостроительный
│   ├── Подкритерий: Плотность застройки
│   ├── Подкритерий: Озеленение
│   └── Подкритерий: Парковки
├── Критерий: Финансовый
│   ├── Подкритерий: NPV
│   ├── Подкритерий: IRR
│   └── Подкритерий: Срок окупаемости
└── Критерий: Социальный
    ├── Подкритерий: Доступность услуг
    ├── Подкритерий: Качество среды
    └── Подкритерий: Устойчивость
```

**Типы узлов:**

```python
class NodeType(str, Enum):
    ROOT = "root"              # Корень (КРТ)
    CRITERION = "criterion"    # Критерий
    SUBCRIT = "subcriterion"   # Подкритерий
    INDICATOR = "indicator"    # Индикатор (измеряемая метрика)
    PLOT = "plot"              # Земельный участок
    EVALUATION = "evaluation"  # Оценка участка
```

**Типы отношений:**

```python
class RelationType(str, Enum):
    HAS_CRITERION = "HAS_CRITERION"        # КРТ → Критерий
    HAS_SUBCRIT = "HAS_SUBCRITERION"       # Критерий → Подкритерий
    HAS_INDICATOR = "HAS_INDICATOR"        # Подкритерий → Индикатор
    EVALUATED_BY = "EVALUATED_BY"          # Участок → Оценка
    REQUIRES = "REQUIRES"                  # Зависимость
```

**Graceful Fallback:**

```python
# backend/core/neo4j_config.py
class Neo4jConnection:
    _instance = None  # Singleton

    def is_available(self) -> bool:
        """Проверка доступности Neo4j"""
        try:
            self.driver.verify_connectivity()
            return True
        except:
            log.warning("Neo4j unavailable, using in-memory fallback")
            return False
```

**Если Neo4j недоступна:**
- Система использует дефолтные веса МАИ из памяти
- Все методы работают с in-memory структурами
- API возвращает `neo4j_available: false` в ответах

**Пример использования:**

```python
from backend.modules.ontology.krt_ontology import KRTOntology
from backend.modules.ontology.neo4j_repository import Neo4jRepository

# Создание онтологии
ontology = KRTOntology()
ontology.add_criterion("Финансовый", weight=0.35)
ontology.add_subcriterion("NPV", "Финансовый", weight=0.6)

# Сохранение в Neo4j
repo = Neo4jRepository()
repo.save_ontology(ontology)

# Загрузка
loaded = repo.load_ontology()
print(loaded.get_weights())  # {"Финансовый": 0.35, ...}
```

---

### 5. Социальные эффекты (F_соц)

**Файлы:**
- `backend/modules/social/fsoc_calculator.py` - Расчет F_соц
- `backend/modules/social/ahp_weights.py` - Интеграция с МАИ

**Формула 2.19:**

```
F_соц = Σ(w_i * x_i) / Σ(w_i)

Где:
- w_i - вес критерия из МАИ (из Neo4j или дефолт)
- x_i - нормализованное значение показателя ∈ [0, 1]

Критерии:
1. Доступность услуг (30%):
   - Детсады / норматив
   - Школы / норматив
   - Поликлиники / норматив

2. Качество среды (40%):
   - Озеленение / 20 м²/чел (идеал)
   - Плотность населения / 3.0 тыс/га (оптимум)

3. Устойчивость (30%):
   - Энергоэффективность (заглушка: 0.8)
   - Экология (заглушка: 0.7)
```

**Код:**

```python
class FsocCalculator:
    def calculate(self, tep: TepResults, params: dict) -> float:
        # Загрузка весов из Neo4j (или дефолт)
        weights = load_ahp_weights()

        # Нормализация показателей
        kindergartens_norm = min(
            tep.kindergartens / (params['population'] * 60/1000),
            1.0
        )

        # Взвешенная сумма
        f_soc = (
            weights['accessibility'] * kindergartens_norm +
            weights['quality'] * greenery_norm +
            weights['sustainability'] * energy_norm
        ) / sum(weights.values())

        return f_soc  # ∈ [0, 1]
```

---

## FRONTEND СТРУКТУРА

### Архитектура

```
React 18 + TypeScript
├── TanStack Query (data fetching + cache)
├── Axios (HTTP client)
├── Recharts (графики)
└── Shadcn UI (компоненты)
```

### Ключевые страницы

**1. BalanceOptimizationPage:**
- Путь: `/balance-optimization`
- Ввод параметров (площадь, плотность, население, нежилое)
- Кнопка "Оптимизировать"
- Вызов: `POST /api/optimizer/balance`

**2. OptimizationResultsPage:**
- Путь: `/optimization-results`
- Таблица результатов (Базовый vs Оптимизированный)
- Графики улучшений
- Экспорт Excel/PDF

**3. FinancialModelPage:**
- Путь: `/financial-model`
- Отображение KPI финмодели
- График выручки/CAPEX по периодам
- Кнопка валидации точности

### API клиент

**Файл:** `frontend/src/api/client.ts`

```typescript
const API_BASE_URL = 'http://localhost:8001/api';

export const api = {
  // Балансировочная оптимизация
  balanceOptimize: async (params: BalanceParams) => {
    const response = await axios.post(
      `${API_BASE_URL}/optimizer/balance`,
      params
    );
    return response.data;
  },

  // Финансовая модель
  getFinancialKPI: async () => {
    const response = await axios.get(`${API_BASE_URL}/fm/kpi`);
    return response.data;
  },

  // Экспорт
  exportExcel: (params: any) => {
    window.open(
      `${API_BASE_URL}/export/excel?${new URLSearchParams(params)}`,
      '_blank'
    );
  }
};
```

**Критические моменты:**

1. **CORS:**
   - Backend должен быть на порту 8001
   - Frontend на 5173
   - Если CORS ошибка → проверить `API_BASE_URL`

2. **Кэширование:**
   - TanStack Query кэширует GET запросы
   - Инвалидация после POST: `queryClient.invalidateQueries(['optimizer'])`

3. **Обработка ошибок:**
   ```typescript
   try {
     const data = await api.balanceOptimize(params);
   } catch (err) {
     if (axios.isAxiosError(err)) {
       console.error(err.response?.data);
     }
   }
   ```

---

## БАЗА ДАННЫХ

### SQLite (Prisma)

**Файл схемы:** `backend/db/schema.prisma`

**Основные таблицы:**

```prisma
model Project {
  id          String   @id @default(uuid())
  name        String
  description String?

  // Параметры
  land_area_ga         Float
  density              Float
  population           Float
  non_residential_ratio Float

  // Результаты
  tep_results      Json?  // TepResults
  optimization_results Json?  // OptimizationResults

  created_at   DateTime @default(now())
  updated_at   DateTime @updatedAt
}

model OptimizationHistory {
  id         String   @id @default(uuid())
  project_id String

  // Входные параметры
  params     Json

  // Результаты
  base_scenario Json
  optimized_scenario Json

  // Метрики
  improvement_npv Float
  improvement_f_soc Float

  created_at DateTime @default(now())
}
```

**Инициализация:**

```bash
cd backend
npx prisma generate  # Генерация Python client
npx prisma db push   # Создание таблиц в SQLite
```

**Использование в Python:**

```python
from backend.db import prisma_client

# Создать проект
project = await prisma_client.project.create({
    'name': 'ЖК Север',
    'land_area_ga': 12.5,
    'density': 2.5,
    ...
})

# Найти проект
project = await prisma_client.project.find_unique(
    where={'id': project_id}
)
```

### Neo4j (опционально)

**Установка:**

```bash
# Neo4j Desktop (рекомендуется)
# 1. Скачать с https://neo4j.com/download/
# 2. Создать БД "krt-ontology"
# 3. Запустить
# 4. Установить пароль

# Или Docker
docker run -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
```

**Подключение:**

```python
# backend/core/neo4j_config.py
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "password"  # Заменить!
```

**Cypher запросы:**

```cypher
// Создать критерий
CREATE (c:Criterion {
  id: 'financial',
  name: 'Финансовый',
  weight: 0.35
})

// Найти все критерии
MATCH (c:Criterion)
RETURN c.name, c.weight

// Иерархия
MATCH (root:Root)-[:HAS_CRITERION]->(c:Criterion)
      -[:HAS_SUBCRITERION]->(sc:Subcriterion)
RETURN root, c, sc
```

---

## API REFERENCE

### Оптимизация

**POST /api/optimizer/balance**

Балансировочная оптимизация.

```json
// Request
{
  "land_area_ga": 12.5,
  "density": 2.5,
  "population": 6250,
  "non_residential_ratio": 0.15
}

// Response
{
  "base_scenario": {
    "tep": {...},
    "financial_kpi": {"npv": 1500.0, "irr": 18.5, ...},
    "social_effect": 0.72
  },
  "optimized_scenario": {
    "optimal_density": 3.2,
    "optimal_non_residential_ratio": 0.18,
    "tep": {...},
    "financial_kpi": {"npv": 2100.0, "irr": 22.1, ...},
    "social_effect": 0.85
  },
  "improvements": {
    "npv_improvement": 40.0,  // %
    "f_soc_improvement": 18.1  // %
  }
}
```

### Финансовая модель

**GET /api/fm/kpi**

Получить KPI финмодели.

```json
// Response
{
  "npv": 1500.0,
  "irr": 18.5,
  "roi": 25.3,
  "payback_period": 48,
  "revenue_total": 5000.0,
  "capex_total": 3500.0,
  "profit": 1500.0
}
```

**GET /api/fm/validate**

Валидация точности FM.

```json
// Response
{
  "status": "passed",
  "max_error_percent": 0.8,
  "kpi": {
    "npv_error": 0.5,
    "irr_error": 0.3
  },
  "time_series": {...},
  "critical_blocks": {...}
}
```

### Онтология

**GET /api/ontology/health**

Проверка Neo4j.

```json
// Response
{
  "neo4j_available": true,
  "node_count": 45,
  "relationship_count": 68
}
```

**GET /api/ontology/criteria**

Получить иерархию критериев.

```json
// Response
{
  "criteria": [
    {
      "id": "financial",
      "name": "Финансовый",
      "weight": 0.35,
      "subcriteria": [
        {"id": "npv", "name": "NPV", "weight": 0.6},
        {"id": "irr", "name": "IRR", "weight": 0.4}
      ]
    },
    ...
  ]
}
```

### Экспорт

**GET /api/export/excel**

Скачать Excel отчет.

```
Query params:
- land_area_ga
- density
- population
- non_residential_ratio

Response: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
```

---

## КРИТИЧЕСКИЕ МОМЕНТЫ

### 1. Производительность

**Проблема:** FM расчет занимает ~5 секунд.

**Решение:**
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cell(ref: str):
    """Кэширование значений ячеек"""
    ...
```

### 2. NaN/Inf в JSON

**Проблема:** `math.inf` не валиден в JSON API.

**Решение:**
```python
import math

for key, val in kpi.items():
    if isinstance(val, float):
        if math.isnan(val) or math.isinf(val):
            kpi[key] = 0.0
```

### 3. CORS ошибки

**Проблема:** Frontend не может подключиться к Backend.

**Решение:**
1. Проверить порт Backend (должен быть 8001)
2. Проверить `API_BASE_URL` в `frontend/src/api/client.ts`
3. Жесткое обновление браузера: Ctrl+Shift+R

### 4. Neo4j недоступна

**Проблема:** Neo4j не установлена или не запущена.

**Решение:**
- Система работает с дефолтными весами
- API возвращает `neo4j_available: false`
- Функциональность НЕ теряется

### 5. Prisma ошибки

**Проблема:** `prisma_client not found`.

**Решение:**
```bash
cd backend
npx prisma generate
```

### 6. Оптимизация не сходится

**Проблема:** `differential_evolution` не находит решение.

**Решение:**
- Увеличить `maxiter` (default 100 → 200)
- Проверить bounds (реалистичные ли?)
- Логировать objective function values

---

## ТЕСТИРОВАНИЕ

### Unit тесты

```bash
cd disser
pytest backend/tests/test_tep_calculator.py -v
pytest backend/tests/test_financial_model.py -v
pytest backend/tests/test_ontology.py -v
```

### Integration тесты

```bash
pytest backend/tests/test_balance_optimizer.py -v
pytest backend/tests/test_financial_model_api.py -v
```

### E2E тесты (Playwright)

```bash
cd frontend
npx playwright test
```

**Пример теста:**

```python
# backend/tests/test_balance_optimizer.py
def test_optimizer_improves_npv():
    """Оптимизатор должен улучшить NPV"""
    result = BalanceOptimizer().optimize({
        'land_area_ga': 12.5,
        'density': 2.5,
        'population': 6250,
        'non_residential_ratio': 0.15
    })

    assert result['optimized']['npv'] > result['base']['npv']
    assert result['improvement_npv'] > 0
```

### Валидация FM точности

```bash
python backend/core/financial_model_validator.py

# Ожидаемый вывод:
# ✓ KPI validation: max error 0.8%
# ✓ Time series validation: max error 1.2%
# ✓ Critical blocks: max error 0.5%
# PASSED: FM accuracy > 99%
```

---

## TROUBLESHOOTING

### Backend не запускается

```bash
# 1. Проверить Python версию
python --version  # Должен быть 3.11+

# 2. Переустановить зависимости
pip install -r requirements.txt --force-reinstall

# 3. Проверить Prisma
cd backend
npx prisma generate
npx prisma db push

# 4. Запустить с отладкой
python -m uvicorn backend.main:app --reload --log-level debug
```

### Frontend не запускается

```bash
# 1. Удалить node_modules
cd frontend
rm -rf node_modules package-lock.json

# 2. Переустановить
npm install

# 3. Проверить порт
# Если 5173 занят → изменить в vite.config.ts

# 4. Запустить
npm run dev
```

### CORS ошибка

```bash
# 1. Проверить порт Backend
lsof -i :8001  # Linux/Mac
netstat -ano | findstr :8001  # Windows

# 2. Проверить API_BASE_URL
grep -r "localhost:8000" frontend/src/  # Должно быть 8001

# 3. Жесткое обновление браузера
# Ctrl+Shift+R или Ctrl+F5
```

### Neo4j ошибка

```bash
# 1. Проверить запущена ли Neo4j
# Neo4j Desktop: зеленая кнопка Start
# Docker: docker ps | grep neo4j

# 2. Проверить пароль
# backend/core/neo4j_config.py → NEO4J_PASSWORD

# 3. Тест подключения
from backend.core.neo4j_config import Neo4jConnection
conn = Neo4jConnection()
print(conn.is_available())  # Должно быть True
```

### Валидация FM не проходит

```bash
# 1. Проверить Excel файл
ls -la backend/data/"Финмодель JOIS.xlsx"

# 2. Перезапустить парсинг
python backend/parsers/scan_full_model.py

# 3. Логи ошибок
python backend/core/financial_model_validator.py 2>&1 | grep ERROR

# 4. Если ошибка > 1%:
#    - Проверить formula_parser_v3.py
#    - Проверить FINANCIAL_MODEL_STRUCTURE
#    - Возможно Excel файл изменился
```

---

## ДОПОЛНИТЕЛЬНЫЕ РЕСУРСЫ

### Документация

- **USER_GUIDE.md** - Руководство пользователя с примерами
- **ARCHITECTURE.md** - Mermaid диаграммы архитектуры
- **DEMO_SCENARIO.md** - Сценарий демонстрации для защиты

### Отчеты разработки

- `agents/executor/REPORTS/` - Подробные отчеты по каждой задаче
- `agents/architect/TASKS/` - Технические задания

### Внешние ссылки

- [FastAPI документация](https://fastapi.tiangolo.com/)
- [Prisma Python](https://prisma-client-py.readthedocs.io/)
- [Neo4j Python Driver](https://neo4j.com/docs/python-manual/current/)
- [SciPy optimize](https://docs.scipy.org/doc/scipy/reference/optimize.html)

---

## КОНТАКТЫ И ПОДДЕРЖКА

**Разработчик:** [Ваше имя]
**Email:** [Ваш email]
**GitHub:** https://github.com/druzhkin/disser2

**Вопросы:**
1. Открыть Issue на GitHub
2. Написать в Telegram (если есть)

---

**Последнее обновление:** 2026-01-18
**Версия:** 1.0.0


