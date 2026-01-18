# Алгоритм оптимизации проекта

## Целевая функция F_soc
- Вектор оптимизации `x = [x_res, x_com, sell_res, sell_com, price_res_mult, price_com_mult]`
- Площади в га:
  - `residential = x_res * 0.8 * site_area_ga`
  - `commercial = x_com * 0.5 * site_area_ga`
  - `social = site_area_ga - residential - commercial`
- Распределение социальной площади:
  - школы — 30%
  - детские сады — 25%
  - спорт — 25%
  - клиники — 20%
- Социальный эффект:
  ```
  F_soc = 0.3*schools + 0.25*kindergartens + 0.25*sport + 0.2*clinics
  ```
  где каждое слагаемое выражается в гектарах.

## Ограничения
- `IRR(result) - 0.12 ≥ 0`
- `(NPV(result) - 0) / 1e6 ≥ 0`
- `0.3 ≤ x_res ≤ 1.0`
- `0.1 ≤ x_com ≤ 1.0`
- `0.5 ≤ sell_res, sell_com ≤ 1.0`
- `0.8 ≤ price_multipliers ≤ 1.5`
- Запрет отрицательной `social_share`.

## Алгоритм SLSQP
1. Валидация входного `CalcRequest`.
2. Построение стартового вектора из текущих долей и коэффициентов.
3. Минимизация `-F_soc(x)` методом SLSQP с ограничениями.
4. Проверка результата и расчёт KPI через `run_model`.
5. Формирование отчёта: параметры, социальный эффект, площади, KPI.

## Обработка ошибок
- Любая ошибка расчёта завершается исключением `OptimizationError`.
- API возвращает `HTTP 400` с деталями ошибки.

## Использование
```python
from backend.modules.optimizer.optimizer import optimize_project
from app.finance.schema import CalcRequest

result = optimize_project(calc_request)
```


