#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory Update Script with Lock Mechanism

Обновляет PROJECT_MEMORY.md на основе последнего отчета
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

# ============================================
# CONFIGURATION
# ============================================

LOCK_FILE = Path(__file__).parent / ".update_lock"
LOCK_TIMEOUT = 30  # секунд
PROJECT_MEMORY = Path(__file__).parent / "PROJECT_MEMORY.md"
REPORTS_DIR = Path(__file__).parent.parent / "executor" / "REPORTS"


# ============================================
# LOCK MECHANISM
# ============================================

class FileLock:
    """Простой механизм блокировки файла"""

    def __init__(self, lock_path: Path, timeout: int = 30):
        self.lock_path = lock_path
        self.timeout = timeout
        self.acquired = False

    def __enter__(self):
        """Попытка захватить блокировку"""
        start_time = time.time()

        while True:
            if not self.lock_path.exists():
                try:
                    # Создаем lock-файл с timestamp
                    with open(self.lock_path, 'w', encoding='utf-8') as f:
                        f.write(json.dumps({
                            'pid': os.getpid(),
                            'timestamp': time.time(),
                            'hostname': os.uname().nodename if hasattr(os, 'uname') else 'unknown'
                        }))
                    self.acquired = True
                    print(f"[memory_update] Lock acquired (PID: {os.getpid()})")
                    return self
                except Exception as e:
                    print(f"[memory_update] Failed to acquire lock: {e}")

            # Проверка на устаревший lock
            if self.lock_path.exists():
                try:
                    with open(self.lock_path, 'r', encoding='utf-8') as f:
                        lock_data = json.loads(f.read())

                    lock_age = time.time() - lock_data.get('timestamp', time.time())

                    if lock_age > self.timeout:
                        print(f"[memory_update] Removing stale lock (age: {lock_age:.1f}s)")
                        self.lock_path.unlink()
                        continue

                except Exception as e:
                    print(f"[memory_update] Error reading lock file: {e}")
                    # Удаляем поврежденный lock
                    if self.lock_path.exists():
                        self.lock_path.unlink()
                    continue

            # Таймаут
            if time.time() - start_time > self.timeout:
                print(f"[memory_update] Lock timeout after {self.timeout}s")
                raise TimeoutError("Could not acquire lock")

            print("[memory_update] Waiting for lock...")
            time.sleep(1)

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Освобождение блокировки"""
        if self.acquired and self.lock_path.exists():
            try:
                self.lock_path.unlink()
                print("[memory_update] Lock released")
            except Exception as e:
                print(f"[memory_update] Error releasing lock: {e}")


# ============================================
# DUPLICATE CHECK
# ============================================

def check_duplicate(text: str, task_id: str) -> bool:
    """Проверяет, есть ли уже запись с таким task_id в памяти"""
    if not PROJECT_MEMORY.exists():
        return False

    content = PROJECT_MEMORY.read_text(encoding='utf-8')

    # Проверяем наличие task_id в памяти
    if f"задачу {task_id}" in content or f"задачи {task_id}" in content:
        return True

    return False


# ============================================
# EXTRACT SECTIONS FROM REPORT
# ============================================

def extract_section(report_text: str, section_name: str) -> str:
    """Извлекает содержимое секции из отчета"""
    lines = report_text.split('\n')
    in_section = False
    section_lines = []

    for line in lines:
        if line.strip().startswith(f'## {section_name}'):
            in_section = True
            continue

        if in_section:
            if line.strip().startswith('## '):
                break
            section_lines.append(line)

    result = '\n'.join(section_lines).strip()
    return result if result else "Описание отсутствует"


# ============================================
# FIND LATEST REPORT
# ============================================

def find_latest_report() -> Path:
    """Находит последний созданный отчет"""
    if not REPORTS_DIR.exists():
        raise FileNotFoundError(f"Reports directory not found: {REPORTS_DIR}")

    reports = list(REPORTS_DIR.glob("*.md"))

    if not reports:
        raise FileNotFoundError("No reports found")

    # Сортируем по времени изменения
    latest = max(reports, key=lambda p: p.stat().st_mtime)
    return latest


# ============================================
# UPDATE MEMORY
# ============================================

def update_memory():
    """Основная функция обновления памяти"""

    print("[memory_update] Starting memory update...")

    # Находим последний отчет
    try:
        latest_report = find_latest_report()
        print(f"[memory_update] Found latest report: {latest_report.name}")
    except FileNotFoundError as e:
        print(f"[memory_update] Error: {e}")
        return

    # Читаем отчет
    report_text = latest_report.read_text(encoding='utf-8')

    # Извлекаем task_id из имени файла
    task_id = latest_report.stem

    # Проверяем дубль
    if check_duplicate(report_text, task_id):
        print(f"[memory_update] Skipped duplicate for {task_id}")
        return

    # Извлекаем секции
    changes = extract_section(report_text, "Изменения")
    testing = extract_section(report_text, "Тестирование")

    # Ограничиваем длину (первые 200 символов)
    if len(changes) > 200:
        changes = changes[:200] + "..."
    if len(testing) > 200:
        testing = testing[:200] + "..."

    # Формируем новую запись
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_entry = f"""- {timestamp}: Исполнитель выполнил задачу {task_id}.
  Изменения: {changes}
  Проверка: {testing}
"""

    # Читаем текущую память
    if not PROJECT_MEMORY.exists():
        print(f"[memory_update] Creating new PROJECT_MEMORY.md")
        # Создаем из шаблона
        template = Path(__file__).parent / "TEMPLATE_PROJECT_MEMORY.md"
        if template.exists():
            memory_content = template.read_text(encoding='utf-8')
        else:
            memory_content = "# 📘 Project Memory\n\n## 📚 Последние решения\n\n"
    else:
        memory_content = PROJECT_MEMORY.read_text(encoding='utf-8')

    # Вставляем новую запись после "## 📚 Последние решения"
    marker = "## 📚 Последние решения"
    if marker in memory_content:
        parts = memory_content.split(marker, 1)
        updated_content = parts[0] + marker + "\n" + new_entry + "\n" + parts[1].lstrip()
    else:
        # Если маркера нет, добавляем в конец
        updated_content = memory_content + "\n\n" + marker + "\n" + new_entry

    # Записываем обновленную память
    PROJECT_MEMORY.write_text(updated_content, encoding='utf-8')

    print(f"[memory_update] Added record from {latest_report.name} at {timestamp}")


# ============================================
# MAIN
# ============================================

def main():
    """Главная функция с обработкой lock'а"""
    try:
        with FileLock(LOCK_FILE, timeout=LOCK_TIMEOUT):
            update_memory()
            print("[memory_update] Memory update completed successfully")

    except TimeoutError:
        print("[memory_update] Failed to acquire lock - another instance is running")
        sys.exit(1)

    except Exception as e:
        print(f"[memory_update] Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
