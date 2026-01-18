# Task 2025-11-19: Sprint 2.2 — Функция F_соц с весами из МАИ (ФИНАЛЬНАЯ ВЕРСИЯ)

## Summary

Реализовать полный модуль социальных эффектов F_соц согласно формуле 2.19 диссертации:
1. Расчет весов критериев из МАИ (AHPWeightsCalculator)
2. Функция F_соц с нормализацией и 5 показателями
3. Интеграция с TepCalculator и AHP_Calculator
4. Fallback на статические веса

**ВАЖНО:** Это критичная задача для защиты диссертации. Текущая реализация optimizer использует неверную формулу.

## Analysis

### Критичность

**Выявлено в аудите оптимизации** (`report_20251119_optimization_audit.md`):
- Текущая F_соц: `площади × статические веса` ❌
- Должна быть: `нормализованные показатели × веса из МАИ` ✅
- Готовность текущей реализации: **10%** от требований диссертации
- **Риск:** Без исправления защита диссертации под угрозой

### Формула из диссертации (2.19)

```
F = w₁·X₁ⁿᵒʳᵐ + w₂·X₂ⁿᵒʳᵐ + w₃·X₃ⁿᵒʳᵐ + w₄·X₄ⁿᵒʳᵐ + w₅·X₅ⁿᵒʳᵐ

где:
- X_i^norm — нормализованный показатель [0, 1]
- w_i — вес критерия (ИЗ МАИ!)

Показатели (табл. 2.10):
1. X₁ — Количество учебных мест (шт): школы + ДОУ
2. X₂ — Количество МСП ритейл (шт)
3. X₃ — Количество рабочих мест (шт)
4. X₄ — Площадь спортивных объектов (м²)
5. X₅ — Площадь объектов медицины (м²)

Веса из МАИ:
w_i = (показатель удаленности)^(-1) × вес объекта
```

### Нормализация

```
X_i^norm = (X_i - X_min) / (X_max - X_min)

Диапазоны:
- Учебные места: [0, 2000] шт
- МСП ритейл: [0, 500] шт
- Рабочие места: [0, 5000] шт
- Спорт: [0, 5000] м²
- Медицина: [0, 3000] м²
```

---

## Actions

### ЧАСТЬ 1: Расчет весов из МАИ

#### 1.1. Создать `backend/modules/social/ahp_weights.py`

```python
from typing import Dict
from backend.models.ahp import AHPResult

class AHPWeightsCalculator:
    """Расчет весов для функции F_соц из МАИ.

    Формула: w_i = distance^(-1) × object_weight
    """

    # Показатели удаленности (минуты) — из диссертации
    DISTANCE_WEIGHTS = {
        "education": 5,      # ДОУ, СОШ — 5 мин
        "medical": 10,       # Поликлиники — 10 мин
        "sport": 15,         # ФОК — 15 мин
        "retail_msp": 10,    # Ритейл МСП — 10 мин
        "jobs": 15,          # Офисы — 15 мин
    }

    def __init__(self):
        """Инициализация калькулятора весов."""
        pass

    def calculate_weights(self, ahp_result: AHPResult) -> Dict[str, float]:
        """
        Расчет весов для F_соц из результатов МАИ.

        Args:
            ahp_result: Результат расчета МАИ с весами критериев

        Returns:
            Словарь весов для каждого показателя F_соц

        Raises:
            ValueError: Если ahp_result некорректен
        """
        # Извлечь веса объектов из МАИ
        object_weights = self._extract_object_weights(ahp_result)

        # Рассчитать веса с учетом удаленности
        raw_weights = {}
        for criterion in self.DISTANCE_WEIGHTS:
            distance = self.DISTANCE_WEIGHTS[criterion]
            object_weight = object_weights.get(criterion, 0.2)

            # Формула: w_i = distance^(-1) × object_weight
            raw_weights[criterion] = (1.0 / distance) * object_weight

        # Нормализовать (сумма = 1)
        total = sum(raw_weights.values())
        if total == 0:
            # Fallback: равные веса
            return {k: 1.0 / len(raw_weights) for k in raw_weights}

        normalized_weights = {k: v / total for k, v in raw_weights.items()}

        return normalized_weights

    def _extract_object_weights(self, ahp_result: AHPResult) -> Dict[str, float]:
        """
        Извлечь веса объектов из результатов МАИ.

        Mapping критериев МАИ → показатели F_соц:
        - socialInfra → education (40%), medical (30%), sport (30%)
        - economics → retail_msp (40%), jobs (60%)
        """
        criteria_scores = ahp_result.criteriaScores

        # Веса из МАИ
        social_infra_weight = criteria_scores.get("socialInfra", 0.3)
        economics_weight = criteria_scores.get("economics", 0.3)

        # Распределение по объектам
        object_weights = {
            "education": social_infra_weight * 0.4,
            "medical": social_infra_weight * 0.3,
            "sport": social_infra_weight * 0.3,
            "retail_msp": economics_weight * 0.4,
            "jobs": economics_weight * 0.6,
        }

        return object_weights

    @staticmethod
    def get_default_weights() -> Dict[str, float]:
        """
        Веса по умолчанию (fallback, если МАИ недоступен).

        Returns:
            Словарь весов с равномерным распределением
        """
        return {
            "education": 0.25,
            "medical": 0.15,
            "sport": 0.15,
            "retail_msp": 0.20,
            "jobs": 0.25,
        }
```

---

### ЧАСТЬ 2: Функция F_соц

#### 2.1. Создать `backend/modules/social/effects.py`

```python
from typing import Dict, Optional
from dataclasses import dataclass
from backend.modules.tep.calculator import TepResult
from backend.core.errors import ValidationError

@dataclass
class NormalizationRanges:
    """Диапазоны для нормализации показателей."""
    education_min: int = 0
    education_max: int = 2000

    retail_msp_min: int = 0
    retail_msp_max: int = 500

    jobs_min: int = 0
    jobs_max: int = 5000

    sport_min: float = 0.0
    sport_max: float = 5000.0

    medical_min: float = 0.0
    medical_max: float = 3000.0

@dataclass
class SocialEffectComponents:
    """Компоненты социального эффекта (нормализованные)."""
    education_norm: float       # [0, 1]
    retail_msp_norm: float      # [0, 1]
    jobs_norm: float            # [0, 1]
    sport_norm: float           # [0, 1]
    medical_norm: float         # [0, 1]

    def to_dict(self) -> Dict[str, float]:
        return {
            "education": self.education_norm,
            "retail_msp": self.retail_msp_norm,
            "jobs": self.jobs_norm,
            "sport": self.sport_norm,
            "medical": self.medical_norm,
        }

@dataclass
class SocialEffectResult:
    """Результат расчета социального эффекта."""
    F_social: float                     # Итоговое значение [0, 1]
    components: SocialEffectComponents  # Компоненты (нормализованные)
    weights: Dict[str, float]           # Использованные веса
    raw_values: Dict[str, float]        # Исходные значения

    def to_dict(self) -> Dict:
        return {
            "F_social": round(self.F_social, 4),
            "components": self.components.to_dict(),
            "weights": self.weights,
            "raw_values": self.raw_values,
        }

class SocialEffectCalculator:
    """Расчет функции социальных эффектов F_соц (формула 2.19)."""

    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        ranges: Optional[NormalizationRanges] = None
    ):
        """
        Инициализация калькулятора.

        Args:
            weights: Веса критериев (из МАИ или по умолчанию)
            ranges: Диапазоны для нормализации
        """
        if weights is None:
            from backend.modules.social.ahp_weights import AHPWeightsCalculator
            weights = AHPWeightsCalculator.get_default_weights()

        self.weights = weights
        self.ranges = ranges or NormalizationRanges()

        # Валидация весов
        self._validate_weights()

    def _validate_weights(self) -> None:
        """Проверка корректности весов."""
        required_keys = {"education", "retail_msp", "jobs", "sport", "medical"}
        if not required_keys.issubset(self.weights.keys()):
            raise ValidationError(
                f"Missing weights. Required: {required_keys}, got: {set(self.weights.keys())}"
            )

        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            raise ValidationError(f"Weights sum must be 1.0, got {total:.2f}")

    def calculate(self, tep_result: TepResult) -> SocialEffectResult:
        """
        Расчет социального эффекта (формула 2.19).

        F = w₁·X₁ⁿᵒʳᵐ + w₂·X₂ⁿᵒʳᵐ + w₃·X₃ⁿᵒʳᵐ + w₄·X₄ⁿᵒʳᵐ + w₅·X₅ⁿᵒʳᵐ

        Args:
            tep_result: Результат расчета ТЭП

        Returns:
            Результат расчета F_соц
        """
        # Извлечь исходные значения
        raw_values = self._extract_raw_values(tep_result)

        # Нормализовать
        components = self._normalize(raw_values)

        # Рассчитать взвешенную сумму
        F_social = (
            self.weights["education"] * components.education_norm +
            self.weights["retail_msp"] * components.retail_msp_norm +
            self.weights["jobs"] * components.jobs_norm +
            self.weights["sport"] * components.sport_norm +
            self.weights["medical"] * components.medical_norm
        )

        return SocialEffectResult(
            F_social=F_social,
            components=components,
            weights=self.weights,
            raw_values=raw_values
        )

    def _extract_raw_values(self, tep_result: TepResult) -> Dict[str, float]:
        """Извлечь исходные значения из TepResult."""
        return {
            "education": float(
                tep_result.social_infra.school_places +
                tep_result.social_infra.kindergarten_places
            ),
            "retail_msp": 0.0,  # TODO: Добавить в TepCalculator
            "jobs": float(tep_result.jobs.total),
            "sport": tep_result.social_infra.sport_area,
            "medical": tep_result.social_infra.medical_area,
        }

    def _normalize(self, raw_values: Dict[str, float]) -> SocialEffectComponents:
        """Нормализовать значения в диапазон [0, 1]."""
        return SocialEffectComponents(
            education_norm=self._normalize_value(
                raw_values["education"],
                self.ranges.education_min,
                self.ranges.education_max
            ),
            retail_msp_norm=self._normalize_value(
                raw_values["retail_msp"],
                self.ranges.retail_msp_min,
                self.ranges.retail_msp_max
            ),
            jobs_norm=self._normalize_value(
                raw_values["jobs"],
                self.ranges.jobs_min,
                self.ranges.jobs_max
            ),
            sport_norm=self._normalize_value(
                raw_values["sport"],
                self.ranges.sport_min,
                self.ranges.sport_max
            ),
            medical_norm=self._normalize_value(
                raw_values["medical"],
                self.ranges.medical_min,
                self.ranges.medical_max
            ),
        )

    @staticmethod
    def _normalize_value(value: float, min_val: float, max_val: float) -> float:
        """Нормализовать значение в [0, 1] с clamping."""
        if max_val == min_val:
            return 0.0

        normalized = (value - min_val) / (max_val - min_val)

        # Clamp to [0, 1]
        return max(0.0, min(1.0, normalized))
```

---

### ЧАСТЬ 3: Интеграция

#### 3.1. Обновить `backend/modules/social/__init__.py`

```python
"""Модуль расчета социальных эффектов."""

from backend.modules.social.effects import (
    SocialEffectCalculator,
    NormalizationRanges,
    SocialEffectComponents,
    SocialEffectResult,
)
from backend.modules.social.ahp_weights import AHPWeightsCalculator

__all__ = [
    "SocialEffectCalculator",
    "NormalizationRanges",
    "SocialEffectComponents",
    "SocialEffectResult",
    "AHPWeightsCalculator",
]
```

---

### ЧАСТЬ 4: Тесты

#### 4.1. Создать `backend/tests/test_ahp_weights.py`

**6 тестов:**
1. `test_calculate_weights_from_ahp()` — веса рассчитываются из МАИ
2. `test_distance_formula()` — формула distance^-1 × weight
3. `test_normalization()` — сумма весов = 1
4. `test_default_weights()` — fallback работает
5. `test_zero_ahp_weights()` — обработка нулевых весов
6. `test_extract_object_weights()` — mapping МАИ → объекты

#### 4.2. Создать `backend/tests/test_social_effects.py`

**8 тестов:**
1. `test_calculate_basic()` — базовый расчет F_соц
2. `test_normalization()` — нормализация работает корректно
3. `test_with_ahp_weights()` — интеграция с AHPWeightsCalculator
4. `test_with_default_weights()` — fallback на default
5. `test_zero_values()` — нулевые значения не ломают расчет
6. `test_to_dict()` — сериализация работает
7. `test_high_values_clamped()` — значения > max → 1.0
8. `test_weights_validation()` — валидация весов (сумма = 1)

---

### ЧАСТЬ 5: Документация

#### 5.1. Создать `backend/docs/SOCIAL_EFFECTS_FINAL.md`

**Разделы:**
1. Назначение и формула 2.19
2. Расчет весов из МАИ (distance^-1 × weight)
3. Нормализация показателей
4. Примеры расчета
5. Интеграция: AHP → Веса → F_соц
6. Fallback на default веса
7. Использование в оптимизации

---

## Output

Исполнитель должен сохранить отчёт в:
`agents/executor/REPORTS/report_20251119_sprint2_social_FINAL.md`

**В отчёте должны быть:**

1. ✅ Статус выполнения каждой части (1-5)
2. ✅ Код всех файлов (`ahp_weights.py`, `effects.py`, `__init__.py`)
3. ✅ 14 тестов (6 + 8)
4. ✅ Результаты linting (no errors)
5. ✅ Документация `SOCIAL_EFFECTS_FINAL.md`
6. ✅ Примеры интеграции: AHP_Calculator → AHPWeightsCalculator → SocialEffectCalculator
7. ✅ Проверка формулы 2.19 из диссертации
8. ✅ Связь с Task 2.3 (интеграция в API)

---

## Constraints

- **Max files:** 6 файлов (ahp_weights.py, effects.py, __init__.py, test_ahp_weights.py, test_social_effects.py, SOCIAL_EFFECTS_FINAL.md)
- **Dependencies:** TepCalculator (Task 2.1), AHP_Calculator
- **No pytest run:** Только структура кода
- **Imports:** `from backend.modules.social import ...`
- **Type hints:** Везде обязательны
- **Dataclasses:** Использовать для структур данных
- **PEP 8:** Следовать стандарту

---

## Acceptance Criteria

- [ ] `backend/modules/social/ahp_weights.py` создан с AHPWeightsCalculator
- [ ] Формула distance^-1 × weight реализована
- [ ] `backend/modules/social/effects.py` создан с SocialEffectCalculator
- [ ] Формула 2.19 (F = Σ w_i × X_i^norm) реализована точно
- [ ] 5 показателей: education, retail_msp, jobs, sport, medical
- [ ] Нормализация работает с clamping
- [ ] 14 тестов написано (6 + 8)
- [ ] Интеграция: AHP_Calculator → AHPWeightsCalculator → SocialEffectCalculator
- [ ] Fallback на default веса работает
- [ ] Валидация весов (сумма = 1)
- [ ] Документация с примерами
- [ ] Нет linting-ошибок
- [ ] Отчёт сохранён в REPORTS/

**Deadline:** 2025-11-21 (2 дня)

---

## Dependencies

**Блокируется задачами:**
- ✅ Task 2.1 — ТЭП Calculator (ВЫПОЛНЕНО)
- ✅ AHP_Calculator реализован

**Блокирует задачи:**
- 2.3 — Интеграция в финансовый движок
- 3.1 — Optimizer с F_соц

---

## Известные проблемы

### TODO: Добавить retail_msp_count в TepCalculator

В текущей реализации TepCalculator отсутствует расчет количества МСП ритейл.

**Временное решение:** Использовать 0.0 для retail_msp

**Постоянное решение:** После Task 2.2 создать Task 2.1.1 для добавления МСП в TepCalculator

---

**Приоритет:** 🔴 P0 (критический путь Sprint 2)

**Сложность:** High (10-12 часов работы)

**Важность для диссертации:** КРИТИЧНО ⚠️


