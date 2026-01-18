# АУДИТ: Критичная проблема с оптимизацией

**Дата:** 2025-11-19
**Статус:** 🔴 КРИТИЧНО

---

## ОБНАРУЖЕННАЯ ПРОБЛЕМА

### ❌ Проблема 1: Используется СТАРАЯ финансовая оптимизация

**Файл:** `disser/frontend/src/pages/Optimization/OptimizationPage.tsx`

**Строки 17-28:**
```typescript
const handleOptimize = async () => {
  setIsOptimizing(true);
  try {
    const result = await runOptimize({ targets, weights });  // ← СТАРЫЙ API!
    setOptimizeResult(result);
  } catch (error) {
    console.error('Optimization failed:', error);
    alert('Ошибка оптимизации');
  } finally {
    setIsOptimizing(false);
  }
};
```

**Проблема:**
- ❌ Вызывается `runOptimize()` — это финансовая оптимизация
- ❌ Параметры: `irrMinAnnual`, `npvMin` — это финансовые показатели
- ❌ НЕ используется `/optimizer/balance` endpoint
- ❌ НЕ используется BalanceOptimizer (формулы 2.20-2.23)

---

### ❌ Проблема 2: BalanceOptimizationPage существует, но не используется

**Файл:** `disser/frontend/src/pages/BalanceOptimization/BalanceOptimizationPage.tsx`

**Состояние:**
- ✅ Страница СОЗДАНА
- ✅ Использует правильный `api.balanceOptimize()`
- ✅ Показывает ранги и коэффициенты K_i
- ✅ Показывает график сходимости
- ❌ НО: Недоступна из главного меню (Results страницы)

---

### ❌ Проблема 3: OptimizationPage вызывает несуществующую функцию

**Строка 20:** `const result = await runOptimize({ targets, weights });`

**Где определена `runOptimize()`?**
```
grep -r "function runOptimize\|const runOptimize" disser/frontend/src/
→ НЕ НАЙДЕНА!
```

**Это вызовет ошибку Runtime!**

---

## ЧТО ДОЛЖНО БЫТЬ

### ✅ Правильная логика для диссертации

Должны быть **две отдельные страницы:**

#### Страница 1: Финансовая оптимизация (старая)
```
/optimization (текущая OptimizationPage)
Параметры: IRR min, NPV min
Цель: Максимизировать NPV/IRR
Результат: CAPEX, Revenue, NPV, IRR, Payback
```

#### Страница 2: Социальная оптимизация (новая, диссертация)
```
/balance-optimization (BalanceOptimizationPage)
Параметры: land_area_ga, density, population
Цель: Максимизировать F_социальный
Результат: F_соц, площади, ранги, коэффициенты K_i
Алгоритм: Формулы 2.20-2.23
```

---

## АРХИТЕКТУРНАЯ ОШИБКА

### ❌ Текущая структура (НЕПРАВИЛЬНАЯ)

```
Frontend (Results.tsx)
    ↓
Кнопка "Оптимизировать"
    ↓
OptimizationPage.tsx
    ↓
runOptimize() ← НЕ СУЩЕСТВУЕТ!
    ↓
???
```

### ✅ Правильная структура

```
Frontend (Sidebar.tsx / Menu)
    ↓
    ├─→ "/optimization" (финансовая)
    │       ↓
    │       OptimizationPage.tsx
    │       ↓
    │       /finance/optimize
    │
    └─→ "/balance-optimization" (социальная)
            ↓
            BalanceOptimizationPage.tsx (уже создана!)
            ↓
            /optimizer/balance
```

---

## КОД, ВЫЗЫВАЮЩИЙ ОШИБКУ

**Файл:** `disser/frontend/src/pages/Optimization/OptimizationPage.tsx`

**Вся страница построена на `runOptimize()`, которая не существует!**

---

## РЕШЕНИЕ

### Вариант 1: Исправить OptimizationPage (2 часа)
- Заменить `runOptimize()` на реальный вызов API
- Вернуть страницу к финансовой оптимизации
- Использовать `/finance/optimize` endpoint

### Вариант 2: Перенаправить на BalanceOptimizationPage (15 мин)
- Переименовать OptimizationPage → FinancialOptimizationPage (или оставить)
- Главная "Оптимизировать" → идет на `/balance-optimization`
- Используется BalanceOptimizationPage (уже готова!)

### Вариант 3: Две отдельные страницы (1 час)
- OptimizationPage → `/optimization` (финансовая)
- BalanceOptimizationPage → `/balance-optimization` (социальная)
- В меню обе опции

---

## РЕКОМЕНДАЦИЯ

### 🎯 Вариант 2: Быстрое исправление

**Почему:**
1. BalanceOptimizationPage уже создана и работает
2. Эта страница соответствует диссертации (формулы 2.20-2.23)
3. Быстро решает проблему (15 минут)

**Что делать:**
1. В `Results.tsx` или главном меню:
   - Кнопка "Оптимизировать" → `/balance-optimization`
2. В `router.tsx`:
   - Убедиться, что маршрут существует
3. Удалить (или оставить как архив):
   - OptimizationPage.tsx с несуществующей `runOptimize()`

**Результат:**
- ✅ Диссертационный алгоритм (2.20-2.23)
- ✅ Правильные результаты (ранги, коэффициенты)
- ✅ Площади растут по-разному (не все на 3.2%)
- ✅ Видна логика оптимизации

---

## КРИТИЧНОСТЬ

🔴 **КРИТИЧНАЯ**

**Почему:**
1. OptimizationPage вызывает несуществующую функцию → Runtime Error
2. BalanceOptimizationPage готова, но недоступна
3. На защите комиссия вернет вопрос: "Где ваш алгоритм из диссертации?"

---

## ДЕЙСТВИЕ

### Немедленно нужно:
1. ✅ Проверить `runOptimize()` в исходном коде
2. ✅ Активировать BalanceOptimizationPage
3. ✅ Добавить кнопку в главное меню

**Время:** 15-30 минут

---

**Архитектор:** AI Executor
**Дата:** 2025-11-19 (01:40)
**Статус:** CRITICAL ISSUE FOUND

