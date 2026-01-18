# Task 007 — Добавить requests в зависимости

**Приоритет:** 🔴 P0  
**Спринт:** 1  
**Оценка:** 0.5 SP (1 час)  
**Статус:** ⏳ Ожидает выполнения

---

## Проблема

Тесты импортируют модуль `requests`, но он отсутствует в `requirements.txt`.

```python
# backend/tests/test_finance_calc.py
import requests  # ModuleNotFoundError: No module named 'requests'
```

---

## Решение

Добавить `requests` в зависимости проекта.

---

## Действия

### Шаг 1: Добавить в requirements.txt

**Файл:** `disser/backend/requirements.txt`

Добавить строку:
```txt
requests==2.31.0
```

### Шаг 2: Установить зависимость

```bash
pip install requests==2.31.0
```

### Шаг 3: Проверить установку

```bash
python -c "import requests; print(requests.__version__)"
```

**Ожидаемый вывод:** `2.31.0`

---

## Критерии приёмки

- [ ] `requests` добавлен в `backend/requirements.txt`
- [ ] Пакет установлен в окружении
- [ ] `import requests` работает без ошибок
- [ ] Версия пакета: 2.31.0

---

## Тестирование

```bash
# Проверить импорт
python -c "import requests"

# Проверить версию
python -c "import requests; print(requests.__version__)"
```

---

## Примечания

- Версия 2.31.0 — стабильная, совместима с Python 3.11
- После установки проверить что тесты не падают на импорте

---

**Результат:** После выполнения создать отчёт `report_007_requests_added.md`



