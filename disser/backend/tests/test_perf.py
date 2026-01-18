#!/usr/bin/env python3
"""
Стресс-тест производительности API
"""

import time
import requests
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed


BASE_URL = "http://localhost:5003/api"

# Тестовый payload
TEST_PAYLOAD = {
    "site": {
        "name": "Performance Test",
        "cadNumber": "77:04:0003006:5823",
        "ownership": "аренда",
        "areaGa": 8.4,
        "densityM2PerHa": 30000
    },
    "structure": [{"code": "ЖИЛЬЕ", "areaM2": 21000}],
    "prices": {"resiPrice": 350000},
    "costs": {},
    "calendar": {
        "preDevQuarters": 4,
        "designQuarters": 4,
        "constructionQuarters": 12,
        "landscapingQuarters": 4
    },
    "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
}


def single_api_call() -> tuple[bool, float]:
    """Выполняет один API вызов и возвращает (успех, время)"""
    start_time = time.time()

    try:
        response = requests.post(
            f"{BASE_URL}/finance/calc",
            json=TEST_PAYLOAD,
            timeout=30
        )

        elapsed = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            # Проверяем корректность ответа
            if 'kpi' in result and 'irrAnnual' in result['kpi'] and result['kpi']['irrAnnual'] > 0:
                return True, elapsed
            else:
                return False, elapsed
        else:
            return False, elapsed

    except Exception as e:
        elapsed = time.time() - start_time
        return False, elapsed


def run_performance_test(num_requests: int = 10, max_workers: int = 3) -> dict:
    """Запускает нагрузочный тест"""
    print(f"🚀 Запуск стресс-теста: {num_requests} запросов, {max_workers} параллельных потоков")

    response_times = []
    success_count = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Запускаем все запросы
        futures = [executor.submit(single_api_call) for _ in range(num_requests)]

        # Собираем результаты
        for i, future in enumerate(as_completed(futures)):
            success, elapsed = future.result()
            response_times.append(elapsed)

            if success:
                success_count += 1
                status = "✅"
            else:
                status = "❌"

            if (i + 1) % 10 == 0 or i == num_requests - 1:
                print(f"   Запрос {i+1:2d}: {status} {elapsed:.3f}s")

    # Анализируем результаты
    results = {
        "total_requests": num_requests,
        "successful_requests": success_count,
        "success_rate": (success_count / num_requests) * 100,
        "response_times": response_times,
        "min_time": min(response_times),
        "max_time": max(response_times),
        "avg_time": statistics.mean(response_times),
        "median_time": statistics.median(response_times),
        "std_dev": statistics.stdev(response_times) if len(response_times) > 1 else 0,
        "p95_time": statistics.quantiles(response_times, n=20)[18] if len(response_times) >= 20 else max(response_times)
    }

    return results


def print_performance_report(results: dict):
    """Выводит отчет о производительности"""
    print("\n📊 ОТЧЕТ О ПРОИЗВОДИТЕЛЬНОСТИ:")
    print(f"Всего запросов: {results['total_requests']}")
    print(f"Успешных: {results['successful_requests']} ({results['success_rate']:.1f}%)")
    print(f"Время отклика (секунды):")
    print(f"   Минимум:  {results['min_time']:.3f}")
    print(f"   Максимум: {results['max_time']:.3f}")
    print(f"   Среднее:  {results['avg_time']:.3f}")
    print(f"   Медиана:  {results['median_time']:.3f}")
    print(f"   95%:      {results['p95_time']:.3f}")
    print(f"   Отклонение: {results['std_dev']:.3f}")

    # Оценка производительности
    avg_time = results['avg_time']
    success_rate = results['success_rate']

    if success_rate >= 95 and avg_time <= 2.0:
        performance_rating = "Отлично"
        icon = "🎉"
    elif success_rate >= 90 and avg_time <= 3.0:
        performance_rating = "Хорошо"
        icon = "✅"
    elif success_rate >= 80 and avg_time <= 5.0:
        performance_rating = "Удовлетворительно"
        icon = "⚠️"
    else:
        performance_rating = "Требует оптимизации"
        icon = "❌"

    print(f"\n{icon} Рейтинг производительности: {performance_rating}")

    # Проверки на соответствие требованиям
    checks = {
        "Успешность ≥ 95%": success_rate >= 95,
        "Среднее время ≤ 2с": avg_time <= 2.0,
        "Максимальное время ≤ 5с": results['max_time'] <= 5.0,
        "Отклонение ≤ 0.5с": results['std_dev'] <= 0.5
    }

    print("\nПроверки требований:")
    for check_name, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"   {status} {check_name}")


def main():
    """Основная функция стресс-теста"""
    print("🔬 Запуск стресс-теста API производительности...")

    try:
        # Предварительная проверка API
        print("Проверка доступности API...")
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print(f"❌ API недоступен: {response.status_code}")
            return

        print("✅ API доступен")

        # Запуск теста
        results = run_performance_test(num_requests=50, max_workers=5)

        # Вывод отчета
        print_performance_report(results)

        # Финальный вердикт
        success_rate = results['success_rate']
        avg_time = results['avg_time']

        if success_rate >= 95 and avg_time <= 2.0:
            print("\n🎉 СТРЕСС-ТЕСТ ПРОЙДЕН! Система готова к нагрузке.")
            return True
        else:
            print("\n⚠️ СТРЕСС-ТЕСТ ПОКАЗАЛ ПРОБЛЕМЫ.")
            print("Рекомендации:")
            if success_rate < 95:
                print("   - Улучшить стабильность API")
            if avg_time > 2.0:
                print("   - Оптимизировать время отклика")
            return False

    except Exception as e:
        print(f"❌ Ошибка стресс-теста: {e}")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
