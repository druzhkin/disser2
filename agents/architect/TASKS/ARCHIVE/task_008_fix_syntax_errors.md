# Task 008 — Исправить syntax errors в тестах

**Приоритет:** 🔴 P0  
**Спринт:** 1  
**Оценка:** 1 SP (2 часа)  
**Статус:** ⏳ Ожидает выполнения

---

## Проблема

3 тестовых файла имеют синтаксические ошибки, которые блокируют сборку тестов.

---

## Решение

Найти и исправить все syntax errors в тестах.

---

## Действия

### Шаг 1: Найти файлы с ошибками

```bash
python -m pytest disser/backend/tests/ --collect-only 2>&1 | grep "SyntaxError"
```

**Ожидаемый вывод:**
```
SyntaxError: invalid syntax (test_X.py, line Y)
SyntaxError: ...
```

### Шаг 2: Проверить каждый файл компилятором

```bash
python -m py_compile disser/backend/tests/test_X.py
```

### Шаг 3: Исправить синтаксис

Типичные ошибки:
- Незакрытые скобки `(`, `[`, `{`
- Неправильные отступы (tabs vs spaces)
- Пропущенные двоеточия `:`
- Неверные кавычки

**Пример исправления:**

```python
# БЫЛО (ошибка):
def test_something()
    result = calculate(
        param1=10,
        param2=20
    # Забыли закрыть скобку

# СТАЛО:
def test_something():
    result = calculate(
        param1=10,
        param2=20
    )
```

### Шаг 4: Проверить исправление

```bash
python -m py_compile disser/backend/tests/test_X.py
# Должен завершиться без вывода
```

### Шаг 5: Проверить все тесты

```bash
python -m pytest disser/backend/tests/ --collect-only
```

**Ожидаемый вывод:**
```
collected 71 items
```

---

## Критерии приёмки

- [ ] Все синтаксические ошибки исправлены
- [ ] `python -m py_compile` проходит для всех тестов
- [ ] `pytest --collect-only` собирает все тесты без SyntaxError
- [ ] Количество собранных тестов: 71+

---

## Тестирование

```bash
# Проверить сборку тестов
python -m pytest disser/backend/tests/ --collect-only

# Проверить что нет syntax errors
echo $?  # Должно быть 0
```

---

## Примечания

- Не исправлять логические ошибки, только синтаксические
- Если тест падает (fails) — это нормально, главное чтобы собирался
- Использовать IDE/editor для автоматического форматирования

---

**Результат:** После выполнения создать отчёт `report_008_syntax_fixed.md`



