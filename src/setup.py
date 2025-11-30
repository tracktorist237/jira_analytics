#!/usr/bin/env python3
"""
Скрипт для настройки структуры проекта
"""

import os
import sys


def create_project_structure():
    """Создание структуры папок и файлов проекта"""

    # Структура директорий
    directories = [
        'config',
        'output',
        'logs',
        'src',
        'tests',
        'scripts'
    ]

    # Создаем директории
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Создана папка: {directory}")

    # Создаем конфигурационный файл
    config_content = """jira:
  base_url: "https://issues.apache.org/jira"
  project_key: "KAFKA"
  timeout: 30

analytics:
  max_results: 1000
  top_users_count: 30

visualization:
  output_dir: "output"
  dpi: 300
"""

    config_path = os.path.join('config', 'config.yaml')
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(config_content)
    print(f"✓ Создан файл: {config_path}")

    print("\n✅ Структура проекта создана успешно!")
    print("📁 Папки: config, output, logs, src, tests, scripts")
    print("⚙️  Файл конфигурации: config/config.yaml")


if __name__ == "__main__":
    create_project_structure()