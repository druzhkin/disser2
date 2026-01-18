# Task 2025-11-19: Sprint 2.1 — ТЭП Calculator

## Summary

Создать модуль расчета технико-экономических показателей (ТЭП) по нормативному методу. Модуль должен рассчитывать площади застройки, количество рабочих мест и объемы социальной инфраструктуры на основе параметров участка и проекта.

## Analysis

### Проблема

1. В диссертации описан нормативный расчет ТЭП — в коде отсутствует
2. Функция F_соц требует данных ТЭП — не откуда брать
3. Optimizer должен варьировать параметры → пересчитывать ТЭП → получать новый F_соц
4. Нет единого модуля для расчета социальной инфраструктуры

### Почему это критично

- **Диссертация:** ТЭП — основа для расчета социальных эффектов (Рис.3.5)
- **Оптимизация:** Без ТЭП невозможно оптимизировать F_соц
- **Прозрачность:** Нормативы должны быть задокументированы и проверяемы

### Требования из диссертации

**Входные данные:**
- Площадь участка (га)
- Плотность застройки (коэфф)
- Количество жителей (чел)
- Доля нежилой застройки (%)

**Выходные данные:**
- Площади:
  - Жилая застройка (м²)
  - Коммерческая застройка (м²)
  - Социальная инфраструктура (м²)
- Рабочие места:
  - В ретейле (чел)
  - В МСП (чел)
- Социальная инфраструктура:
  - Школьные места (мест)
  - Места в детских садах (мест)
  - Площадь спортивных объектов (м²)
  - Площадь медицинских объектов (м²)
  - Площадь благоустройства (м²)

### Нормативы

**Источники:**
- СП 42.13330.2016 (Градостроительство)
- СанПиН 2.1.3684-21 (Санитарные нормы)
- Методические рекомендации по проектированию КРТ (Минстрой)

**Коэффициенты:**
```python
NORMS = {
    # Площади
    "living_area_per_resident": 30,  # м² на человека
    "retail_ratio": 0.10,             # 10% от жилой площади
    "social_ratio": 0.05,             # 5% от жилой площади

    # Рабочие места
    "jobs_per_100m2_retail": 2.5,     # рабочих мест на 100 м² ретейла
    "jobs_per_100m2_commercial": 10,  # рабочих мест на 100 м² коммерции

    # Социальная инфраструктура (на 1000 жителей)
    "school_places_per_1000": 125,    # мест
    "kindergarten_places_per_1000": 75,  # мест
    "sport_area_per_resident": 0.2,   # м² на человека
    "medical_area_per_resident": 0.15,  # м² на человека

    # Благоустройство
    "green_area_ratio": 0.25,         # 25% от площади участка
}
```

## Actions

### 1. Создать `backend/modules/tep/calculator.py`

**Структура:**

```python
from typing import Dict, Optional
from dataclasses import dataclass
from backend.core.errors import ValidationError

@dataclass
class TepInput:
    """Входные данные для расчета ТЭП."""
    land_area_ga: float  # Площадь участка (га)
    density: float       # Плотность застройки
    population: int      # Количество жителей
    non_residential_ratio: float = 0.15  # Доля нежилой (по умолчанию 15%)

    def validate(self) -> None:
        """Валидация входных данных."""
        if self.land_area_ga <= 0:
            raise ValidationError("Площадь участка должна быть > 0")
        if not (1.0 <= self.density <= 5.0):
            raise ValidationError("Плотность должна быть в диапазоне [1.0, 5.0]")
        if self.population < 0:
            raise ValidationError("Население не может быть отрицательным")
        if not (0 <= self.non_residential_ratio <= 0.5):
            raise ValidationError("Доля нежилой должна быть в [0, 0.5]")

@dataclass
class TepAreas:
    """Площади застройки."""
    residential: float      # Жилая (м²)
    retail: float           # Ретейл (м²)
    commercial: float       # Коммерческая (м²)
    social: float           # Социальная (м²)
    total_built: float      # Общая застройка (м²)

@dataclass
class TepJobs:
    """Рабочие места."""
    retail: int             # В ретейле
    commercial: int         # В коммерции
    total: int              # Всего

@dataclass
class TepSocialInfra:
    """Социальная инфраструктура."""
    school_places: int      # Школьные места
    kindergarten_places: int  # Места в садах
    sport_area: float       # Спортивные объекты (м²)
    medical_area: float     # Медицинские объекты (м²)
    green_area: float       # Благоустройство (м²)

@dataclass
class TepResult:
    """Результат расчета ТЭП."""
    input_data: TepInput
    areas: TepAreas
    jobs: TepJobs
    social_infra: TepSocialInfra

    def to_dict(self) -> Dict:
        """Преобразование в словарь."""
        return {
            "input": {
                "land_area_ga": self.input_data.land_area_ga,
                "density": self.input_data.density,
                "population": self.input_data.population,
                "non_residential_ratio": self.input_data.non_residential_ratio,
            },
            "areas": {
                "residential": self.areas.residential,
                "retail": self.areas.retail,
                "commercial": self.areas.commercial,
                "social": self.areas.social,
                "total_built": self.areas.total_built,
            },
            "jobs": {
                "retail": self.jobs.retail,
                "commercial": self.jobs.commercial,
                "total": self.jobs.total,
            },
            "social_infra": {
                "school_places": self.social_infra.school_places,
                "kindergarten_places": self.social_infra.kindergarten_places,
                "sport_area": self.social_infra.sport_area,
                "medical_area": self.social_infra.medical_area,
                "green_area": self.social_infra.green_area,
            }
        }

class TepCalculator:
    """Расчет технико-экономических показателей по нормативам."""

    def __init__(self, norms: Optional[Dict] = None):
        """
        Инициализация калькулятора.

        Args:
            norms: Пользовательские нормативы (опционально)
        """
        self.norms = norms or self._get_default_norms()

    @staticmethod
    def _get_default_norms() -> Dict:
        """Получить нормативы по умолчанию."""
        return {
            "living_area_per_resident": 30,
            "retail_ratio": 0.10,
            "social_ratio": 0.05,
            "jobs_per_100m2_retail": 2.5,
            "jobs_per_100m2_commercial": 10,
            "school_places_per_1000": 125,
            "kindergarten_places_per_1000": 75,
            "sport_area_per_resident": 0.2,
            "medical_area_per_resident": 0.15,
            "green_area_ratio": 0.25,
        }

    def calculate(self, input_data: TepInput) -> TepResult:
        """
        Расчет всех ТЭП.

        Args:
            input_data: Входные данные

        Returns:
            Результат расчета

        Raises:
            ValidationError: Если входные данные невалидны
        """
        input_data.validate()

        areas = self._calculate_areas(input_data)
        jobs = self._calculate_jobs(areas)
        social_infra = self._calculate_social_infra(input_data)

        return TepResult(
            input_data=input_data,
            areas=areas,
            jobs=jobs,
            social_infra=social_infra
        )

    def _calculate_areas(self, input_data: TepInput) -> TepAreas:
        """Расчет площадей застройки."""
        # Общая площадь застройки = плотность × площадь участка
        land_area_m2 = input_data.land_area_ga * 10_000  # га → м²
        total_built = input_data.density * land_area_m2

        # Жилая площадь
        residential = total_built * (1 - input_data.non_residential_ratio)

        # Нежилая площадь
        non_residential = total_built * input_data.non_residential_ratio
        retail = non_residential * self.norms["retail_ratio"] / input_data.non_residential_ratio
        commercial = non_residential - retail

        # Социальная инфраструктура (часть жилой)
        social = residential * self.norms["social_ratio"]
        residential = residential - social

        return TepAreas(
            residential=round(residential, 2),
            retail=round(retail, 2),
            commercial=round(commercial, 2),
            social=round(social, 2),
            total_built=round(total_built, 2)
        )

    def _calculate_jobs(self, areas: TepAreas) -> TepJobs:
        """Расчет количества рабочих мест."""
        jobs_retail = int(
            areas.retail / 100 * self.norms["jobs_per_100m2_retail"]
        )
        jobs_commercial = int(
            areas.commercial / 100 * self.norms["jobs_per_100m2_commercial"]
        )

        return TepJobs(
            retail=jobs_retail,
            commercial=jobs_commercial,
            total=jobs_retail + jobs_commercial
        )

    def _calculate_social_infra(self, input_data: TepInput) -> TepSocialInfra:
        """Расчет социальной инфраструктуры."""
        pop = input_data.population
        land_area_m2 = input_data.land_area_ga * 10_000

        # Места в школах и садах (на 1000 жителей)
        school_places = int(
            pop / 1000 * self.norms["school_places_per_1000"]
        )
        kindergarten_places = int(
            pop / 1000 * self.norms["kindergarten_places_per_1000"]
        )

        # Площади объектов (на человека)
        sport_area = round(
            pop * self.norms["sport_area_per_resident"], 2
        )
        medical_area = round(
            pop * self.norms["medical_area_per_resident"], 2
        )

        # Благоустройство (% от площади участка)
        green_area = round(
            land_area_m2 * self.norms["green_area_ratio"], 2
        )

        return TepSocialInfra(
            school_places=school_places,
            kindergarten_places=kindergarten_places,
            sport_area=sport_area,
            medical_area=medical_area,
            green_area=green_area
        )
```

### 2. Создать `backend/modules/tep/__init__.py`

```python
"""Модуль расчета технико-экономических показателей (ТЭП)."""

from backend.modules.tep.calculator import (
    TepCalculator,
    TepInput,
    TepResult,
    TepAreas,
    TepJobs,
    TepSocialInfra,
)

__all__ = [
    "TepCalculator",
    "TepInput",
    "TepResult",
    "TepAreas",
    "TepJobs",
    "TepSocialInfra",
]
```

### 3. Создать `backend/tests/test_tep.py`

**Минимум 10 тестов:**

```python
import pytest
from backend.modules.tep import (
    TepCalculator,
    TepInput,
    TepResult,
)
from backend.core.errors import ValidationError

class TestTepInput:
    """Тесты валидации входных данных."""

    def test_valid_input(self):
        """Валидные данные проходят проверку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=2.5,
            population=5000,
            non_residential_ratio=0.15
        )
        input_data.validate()  # Не должно быть ошибок

    def test_invalid_land_area(self):
        """Отрицательная площадь вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=-1,
            density=2.5,
            population=5000
        )
        with pytest.raises(ValidationError):
            input_data.validate()

    def test_invalid_density(self):
        """Плотность вне диапазона вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=0.5,  # < 1.0
            population=5000
        )
        with pytest.raises(ValidationError):
            input_data.validate()

    def test_invalid_non_residential_ratio(self):
        """Доля нежилой > 0.5 вызывает ошибку."""
        input_data = TepInput(
            land_area_ga=12.5,
            density=2.5,
            population=5000,
            non_residential_ratio=0.6  # > 0.5
        )
        with pytest.raises(ValidationError):
            input_data.validate()

class TestTepCalculator:
    """Тесты расчета ТЭП."""

    def test_calculate_areas(self):
        """Расчет площадей работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,  # 100 000 м²
            density=2.0,        # → 200 000 м² застройки
            population=5000,
            non_residential_ratio=0.2  # 20% нежилой
        )

        result = calc.calculate(input_data)

        # Проверки
        assert result.areas.total_built == 200_000
        assert result.areas.residential + result.areas.retail + \
               result.areas.commercial + result.areas.social == pytest.approx(200_000, rel=0.01)
        assert result.areas.residential > 0
        assert result.areas.retail > 0

    def test_calculate_jobs(self):
        """Расчет рабочих мест работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000,
            non_residential_ratio=0.2
        )

        result = calc.calculate(input_data)

        assert result.jobs.total > 0
        assert result.jobs.retail > 0
        assert result.jobs.commercial > 0
        assert result.jobs.total == result.jobs.retail + result.jobs.commercial

    def test_calculate_social_infra(self):
        """Расчет социальной инфраструктуры работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)

        # На 5000 жителей должно быть:
        # Школьные места: 5000 / 1000 * 125 = 625
        assert result.social_infra.school_places == 625

        # Места в садах: 5000 / 1000 * 75 = 375
        assert result.social_infra.kindergarten_places == 375

        # Спорт: 5000 * 0.2 = 1000 м²
        assert result.social_infra.sport_area == 1000

        # Медицина: 5000 * 0.15 = 750 м²
        assert result.social_infra.medical_area == 750

        # Благоустройство: 100 000 м² * 0.25 = 25 000 м²
        assert result.social_infra.green_area == 25_000

    def test_custom_norms(self):
        """Пользовательские нормативы применяются корректно."""
        custom_norms = TepCalculator._get_default_norms()
        custom_norms["school_places_per_1000"] = 150  # Увеличить норматив

        calc = TepCalculator(norms=custom_norms)
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)

        # Школьные места: 5000 / 1000 * 150 = 750
        assert result.social_infra.school_places == 750

    def test_to_dict(self):
        """Преобразование в словарь работает."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=5000
        )

        result = calc.calculate(input_data)
        result_dict = result.to_dict()

        assert "input" in result_dict
        assert "areas" in result_dict
        assert "jobs" in result_dict
        assert "social_infra" in result_dict
        assert result_dict["input"]["land_area_ga"] == 10.0

    def test_zero_population(self):
        """При нулевом населении социальная инфраструктура = 0."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=2.0,
            population=0
        )

        result = calc.calculate(input_data)

        assert result.social_infra.school_places == 0
        assert result.social_infra.kindergarten_places == 0
        assert result.social_infra.sport_area == 0
        assert result.social_infra.medical_area == 0

    def test_minimum_density(self):
        """Минимальная плотность 1.0 работает корректно."""
        calc = TepCalculator()
        input_data = TepInput(
            land_area_ga=10.0,
            density=1.0,  # Минимум
            population=2000
        )

        result = calc.calculate(input_data)

        assert result.areas.total_built == 100_000  # 10 га × 1.0
```

### 4. Создать `backend/docs/TEP_NORMS.md`

Документация нормативов:

```markdown
# Нормативы расчета ТЭП

## Источники

1. **СП 42.13330.2016** — Градостроительство. Планировка и застройка городских и сельских поселений
2. **СанПиН 2.1.3684-21** — Санитарно-эпидемиологические требования к содержанию территорий городских и сельских поселений
3. **Методические рекомендации по проектированию КРТ** (Минстрой РФ, 2020)

## Площади застройки

| Параметр | Значение | Источник |
|----------|----------|----------|
| Жилая площадь на 1 жителя | 30 м² | СП 42.13330 п.5.1 |
| Доля ретейла | 10% от жилой | Методич. рекомендации |
| Доля социальной | 5% от жилой | СанПиН 2.1.3684 |

## Рабочие места

| Параметр | Значение | Источник |
|----------|----------|----------|
| Ретейл | 2.5 рабочих мест на 100 м² | Экспертная оценка |
| Коммерция | 10 рабочих мест на 100 м² | Экспертная оценка |

## Социальная инфраструктура (на 1000 жителей)

| Объект | Норматив | Источник |
|--------|----------|----------|
| Школьные места | 125 мест | СанПиН 2.4.2.2821-10 |
| Места в детских садах | 75 мест | СанПиН 2.4.1.3049-13 |
| Спортивные объекты | 0.2 м² на человека | СП 31-115-2006 |
| Медицинские объекты | 0.15 м² на человека | СанПиН 2.1.3.2630-10 |

## Благоустройство

| Параметр | Значение | Источник |
|----------|----------|----------|
| Озеленение и благоустройство | 25% площади участка | СП 42.13330 п.7.5 |

## Примеры расчета

### Пример 1: Типовой проект

**Входные данные:**
- Площадь участка: 12.5 га
- Плотность застройки: 2.5
- Население: 6250 жителей
- Доля нежилой: 15%

**Расчет:**

1. **Общая площадь застройки:**
   ```
   12.5 га × 10 000 м²/га × 2.5 = 312 500 м²
   ```

2. **Жилая площадь:**
   ```
   312 500 м² × (1 - 0.15) = 265 625 м²
   Социальная инфраструктура: 265 625 × 0.05 = 13 281 м²
   Чистая жилая: 265 625 - 13 281 = 252 344 м²
   ```

3. **Нежилая площадь:**
   ```
   Всего: 312 500 × 0.15 = 46 875 м²
   Ретейл: 46 875 × 0.10 / 0.15 = 31 250 м²
   Коммерция: 46 875 - 31 250 = 15 625 м²
   ```

4. **Рабочие места:**
   ```
   Ретейл: 31 250 / 100 × 2.5 = 781 мест
   Коммерция: 15 625 / 100 × 10 = 1563 мест
   Всего: 2344 мест
   ```

5. **Социальная инфраструктура:**
   ```
   Школьные места: 6250 / 1000 × 125 = 781 мест
   Детские сады: 6250 / 1000 × 75 = 469 мест
   Спорт: 6250 × 0.2 = 1250 м²
   Медицина: 6250 × 0.15 = 938 м²
   Благоустройство: 125 000 м² × 0.25 = 31 250 м²
   ```

## Ограничения и допущения

1. **Население** рассчитывается как: `Жилая площадь / 30 м² на человека`
2. **Доля нежилой** не может превышать 50% (требование диссертации)
3. **Плотность застройки** ограничена диапазоном [1.0, 5.0]
4. **Социальная инфраструктура** включает школы, сады, спорт, медицину
5. **Благоустройство** включает парки, скверы, пешеходные зоны

## Примечания

- Все нормативы округляются до целых (для мест) или до 2 знаков (для площадей)
- При оптимизации допускается отклонение ±10% от нормативов
- Для конкретных проектов нормативы могут корректироваться градостроительным планом
```

### 5. Обновить `requirements.txt`

Добавить (если отсутствует):
```
dataclasses>=0.6  # Для Python < 3.7 (если нужно)
```

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint2_tep.md`

**В отчёте должны быть:**

1. ✅ Статус выполнения каждого действия
2. ✅ Код файлов `calculator.py`, `__init__.py`, `test_tep.py`
3. ✅ Результаты linting (no errors)
4. ✅ Документация `TEP_NORMS.md`
5. ✅ Примеры расчетов с проверкой
6. ✅ Тесты структура (не запускать pytest)
7. ✅ Связь с задачей 2.2 (F_соц)

---

## Constraints

- **Max files:** 4 файла (calculator.py, __init__.py, test_tep.py, TEP_NORMS.md)
- **No DB:** Модуль standalone, без внешних зависимостей
- **No pytest run:** Только структура кода, не запускать тесты
- **Imports:** `from backend.modules.tep import ...`
- **Type hints:** Везде обязательны
- **Dataclasses:** Использовать для структур данных
- **PEP 8:** Следовать стандарту

---

## Acceptance Criteria

- [ ] `backend/modules/tep/calculator.py` создан с классами TepCalculator, TepInput, TepResult
- [ ] `backend/modules/tep/__init__.py` создан с экспортами
- [ ] 10 тестов в `backend/tests/test_tep.py`
- [ ] Документация `backend/docs/TEP_NORMS.md` с нормативами
- [ ] Нет linting-ошибок
- [ ] Все dataclasses с type hints
- [ ] Валидация входных данных работает
- [ ] Примеры расчета в документации проверены
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-22 (3 дня)

---

## Dependencies

**Блокируется задачами:**
- ✅ Sprint 1.1, 1.2 — завершены

**Блокирует задачи:**
- 2.2 - Функция F_соц (требует данные ТЭП)
- 3.1 - Optimizer (требует ТЭП для варьирования)

---

**Приоритет:** 🔴 P0 (критический путь Sprint 2)

**Сложность:** Medium-High (8-10 часов работы)


