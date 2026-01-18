from typing import List, Optional


def npv(rate: float, cf: List[float]) -> float:
    return float(sum(cf[t] / (1 + rate) ** (t + 1) for t in range(len(cf))))


def irr(cf: List[float], guess: float = 0.1, tol: float = 1e-7, maxit: int = 100) -> float:
    """Вычисление IRR методом Ньютона-Рафсона."""
    if all(x <= 0 for x in cf):
        return -1.0  # все отрицательные потоки
    if all(x >= 0 for x in cf):
        return 0.0   # все положительные потоки

    r = guess
    for _ in range(maxit):
        npv_val = sum(cf[t] / ((1 + r) ** (t + 1)) for t in range(len(cf)))
        d_npv = sum(- (t + 1) * cf[t] / ((1 + r) ** (t + 2)) for t in range(len(cf)))

        if abs(npv_val) < tol:
            return round(r, 4)
        if abs(d_npv) < 1e-12:
            break

        r_new = r - npv_val / d_npv

        # ограничим ставку для устойчивости
        if r_new < -0.999:
            r_new = -0.999
        elif r_new > 10.0:  # очень высокая ставка
            r_new = 10.0

        if abs(r_new - r) < tol:
            return round(r_new, 4)

        r = r_new

    return round(r, 4)


def payback(cf: List[float]) -> Optional[int]:
    cum = 0.0
    for t, x in enumerate(cf, start=1):
        cum += x
        if cum >= 0:
            return t
    return None


def roi(total_rev: float, total_cost: float) -> float:
    denom = total_cost if abs(total_cost) > 1e-6 else 1e-6
    return (total_rev - total_cost) / denom


