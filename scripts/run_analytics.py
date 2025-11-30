#!/usr/bin/env python3
"""
Программное средство для аналитики задач JIRA
"""

import sys
import os
import logging

# Добавляем корневую директорию проекта в путь Python
current_script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_script_dir)

# Добавляем project_root в sys.path
if project_root not in sys.path:
    sys.path.insert(0, project_root)

print(f"📁 Project root: {project_root}")
print(f"🐍 Python path: {sys.path}")

try:
    from src.jira_client import JiraClient
    from src.data_processor import DataProcessor
    from src.visualizer import Visualizer
    from src.config import Config

    print("✅ Все модули успешно импортированы!")
except ImportError as e:
    print(f"❌ Ошибка импорта модулей: {e}")
    print("Доступные модули в src:")
    src_path = os.path.join(project_root, 'src')
    if os.path.exists(src_path):
        for file in os.listdir(src_path):
            if file.endswith('.py'):
                print(f"  - {file}")
    sys.exit(1)


def setup_logging():
    """Настройка логирования"""
    log_dir = os.path.join(project_root, "logs")
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'jira_analytics.log'), encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )


def ensure_directories():
    """Создание необходимых директорий"""
    directories = [
        os.path.join(project_root, 'output'),
        os.path.join(project_root, 'logs')
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def main():
    """Основная функция приложения"""
    try:
        setup_logging()
        ensure_directories()
        logger = logging.getLogger(__name__)

        logger.info("Запуск JIRA Analytics...")

        # Загрузка конфигурации
        config = Config()
        jira_config = config.get_jira_config()
        project_name = jira_config.get('project_key', 'KAFKA')

        # Инициализация компонентов
        jira_client = JiraClient(config)
        data_processor = DataProcessor()
        visualizer = Visualizer(output_dir=os.path.join(project_root, 'output'))

        logger.info(f"Анализ проекта: {project_name}")

        # Получение данных
        logger.info("Получение закрытых задач...")
        closed_issues = jira_client.get_closed_issues()

        logger.info("Получение всех задач...")
        all_issues = jira_client.get_all_issues()

        if not closed_issues:
            logger.warning("Не найдено закрытых задач для анализа")
            return

        # Анализ данных
        logger.info("Анализ времени в открытом состоянии...")
        open_times = data_processor.calculate_open_time(closed_issues)

        logger.info("Анализ времени по состояниям...")
        state_times = data_processor.calculate_state_times(closed_issues)

        logger.info("Анализ ежедневной статистики...")
        daily_data = data_processor.calculate_daily_issues(all_issues)

        logger.info("Анализ статистики пользователей...")
        user_stats = data_processor.calculate_user_statistics(all_issues)

        logger.info("Получение задач с worklog...")
        issues_with_worklogs = jira_client.get_issues_with_worklogs()
        worklog_times = data_processor.calculate_worklog_time(issues_with_worklogs)

        logger.info("Анализ распределения по приоритетам...")
        priority_dist = data_processor.calculate_priority_distribution(all_issues)

        # Создание визуализаций
        logger.info("Создание визуализаций...")

        charts_created = 0

        if open_times:
            visualizer.create_open_time_histogram(open_times, project_name)
            logger.info("✓ Гистограмма времени в открытом состоянии создана")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для гистограммы времени в открытом состоянии")

        if state_times:
            visualizer.create_state_time_charts(state_times, project_name)
            logger.info("✓ Диаграммы времени по состояниям созданы")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для диаграмм времени по состояниям")

        if not daily_data.empty:
            visualizer.create_daily_issues_chart(daily_data, project_name)
            logger.info("✓ График ежедневных задач создан")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для графика ежедневных задач")

        if user_stats:
            visualizer.create_user_statistics_chart(user_stats, project_name)
            logger.info("✓ График статистики пользователей создан")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для графика статистики пользователей")

        if worklog_times:
            visualizer.create_worklog_histogram(worklog_times, project_name)
            logger.info("✓ Гистограмма worklog создана")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для гистограммы worklog")

        if priority_dist:
            visualizer.create_priority_chart(priority_dist, project_name)
            logger.info("✓ График приоритетов создан")
            charts_created += 1
        else:
            logger.warning("✗ Нет данных для графика приоритетов")

        logger.info("Аналитика завершена успешно!")
        logger.info(f"Результаты сохранены в папке: {visualizer.output_dir}")

        # Вывод сводки
        print("\n" + "=" * 50)
        print("СВОДКА ВЫПОЛНЕНИЯ:")
        print(f"✓ Проанализировано закрытых задач: {len(closed_issues)}")
        print(f"✓ Проанализировано всех задач: {len(all_issues)}")
        print(f"✓ Создано графиков: {charts_created}/6")
        print(f"📊 Результаты в папке: {visualizer.output_dir}")
        print("=" * 50)

    except Exception as e:
        logging.error(f"Критическая ошибка: {e}", exc_info=True)
        print(f"❌ Ошибка выполнения: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()