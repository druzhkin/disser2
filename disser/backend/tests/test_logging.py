#!/usr/bin/env python3
"""
Тест логирования - проверяет создание лог-файлов
"""

import os
import glob
from core.logger import get_logger


def test_logs_exist():
    """Проверяет, что логи создаются"""
    logger = get_logger("test")

    # Пишем тестовое сообщение
    logger.info("Test log message for validation")

    # Ищем лог-файлы
    log_dir = "logs"
    if not os.path.exists(log_dir):
        raise AssertionError(f"Logs directory does not exist: {log_dir}")

    log_files = glob.glob(os.path.join(log_dir, "system_*.log"))
    if not log_files:
        raise AssertionError("No log files found")

    # Проверяем содержимое последнего лог-файла
    latest_log = max(log_files, key=os.path.getctime)

    with open(latest_log, 'r', encoding='utf-8') as f:
        content = f.read()

    if "Test log message for validation" not in content:
        raise AssertionError("Test message not found in log file")

    print(f"✅ Logs validation passed. Found {len(log_files)} log files.")
    print(f"   Latest log: {latest_log}")
    print(f"   Log size: {os.path.getsize(latest_log)} bytes")


if __name__ == "__main__":
    test_logs_exist()
