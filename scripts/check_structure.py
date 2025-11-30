#!/usr/bin/env python3
"""
Скрипт для проверки структуры проекта
"""

import os
import sys


def check_project_structure():
    """Проверка структуры проекта"""
    print("🔍 Проверка структуры проекта...")

    required_dirs = ['src', 'config', 'scripts']
    required_files = [
        'src/__init__.py',
        'src/jira_client.py',
        'src/data_processor.py',
        'src/visualizer.py',
        'src/config.py',
        'config/config.yaml',
        'scripts/run_analytics.py',
        'requirements.txt'
    ]

    all_ok = True

    # Проверка папок
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ Папка '{directory}' найдена")
        else:
            print(f"✗ Папка '{directory}' не найдена")
            all_ok = False

    # Проверка файлов
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ Файл '{file_path}' найден")
        else:
            print(f"✗ Файл '{file_path}' не найден")
            all_ok = False

    # Проверка Python пути
    print(f"\n📁 Текущий рабочий каталог: {os.getcwd()}")
    print(f"🐍 Python path: {sys.path}")

    if all_ok:
        print("\n✅ Структура проекта корректна!")
    else:
        print("\n❌ Есть проблемы со структурой проекта")

    return all_ok


if __name__ == "__main__":
    check_project_structure()