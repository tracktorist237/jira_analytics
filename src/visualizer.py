import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import logging
from typing import List, Dict, Any, Tuple
import os
from datetime import datetime


class Visualizer:
    """Класс для создания визуализаций аналитики JIRA"""

    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.logger = logging.getLogger(__name__)
        os.makedirs(output_dir, exist_ok=True)

        # Настройка стиля графиков и шрифтов
        plt.style.use('seaborn-v0_8')
        self._setup_fonts()

    def _setup_fonts(self):
        """Настройка шрифтов для поддержки Unicode"""
        try:
            # Пробуем установить шрифт, который поддерживает Unicode
            plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial Unicode MS', 'SimHei', 'Microsoft YaHei']
            plt.rcParams['axes.unicode_minus'] = False
        except:
            # Если шрифты не доступны, используем стандартные
            self.logger.warning("Unicode шрифты не доступны, используются стандартные")

    def create_open_time_histogram(self, open_times: List[float], project_name: str):
        """Создать гистограмму времени в открытом состоянии"""
        plt.figure(figsize=(12, 8))

        # Фильтруем выбросы (берем 95-й перцентиль)
        if open_times:
            threshold = np.percentile(open_times, 95)
            filtered_times = [t for t in open_times if t <= threshold]
        else:
            filtered_times = []

        plt.hist(filtered_times, bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        plt.xlabel('Time in Open State (days)', fontsize=12)
        plt.ylabel('Number of Tasks', fontsize=12)
        plt.title(f'Open Time Histogram\nProject: {project_name}', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        # Добавляем статистику
        if filtered_times:
            mean_time = np.mean(filtered_times)
            median_time = np.median(filtered_times)
            plt.axvline(mean_time, color='red', linestyle='--', label=f'Mean: {mean_time:.1f} days')
            plt.axvline(median_time, color='green', linestyle='--', label=f'Median: {median_time:.1f} days')
            plt.legend()

        plt.tight_layout()
        filename = os.path.join(self.output_dir, "open_time_histogram.png")
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        self.logger.info(f"Гистограмма сохранена: {filename}")

    def create_state_time_charts(self, state_times: Dict[str, List[float]], project_name: str):
        """Создать диаграммы времени по состояниям"""
        for state, times in state_times.items():
            if times:  # Только для состояний с данными
                plt.figure(figsize=(10, 6))

                # Фильтруем выбросы
                threshold = np.percentile(times, 95) if times else 0
                filtered_times = [t for t in times if t <= threshold]

                plt.hist(filtered_times, bins=30, alpha=0.7, color='lightcoral', edgecolor='black')
                plt.xlabel(f'Time in State: {state} (days)', fontsize=12)
                plt.ylabel('Number of Tasks', fontsize=12)
                plt.title(f'Time Distribution in State: {state}\nProject: {project_name}',
                          fontsize=12, fontweight='bold')
                plt.grid(True, alpha=0.3)

                plt.tight_layout()
                safe_state = state.replace(' ', '_').replace('/', '_').replace('\\', '_')
                filename = os.path.join(self.output_dir, f"state_time_{safe_state}.png")
                plt.savefig(filename, dpi=300, bbox_inches='tight')
                plt.close()

        self.logger.info(f"Диаграммы состояний сохранены в {self.output_dir}")

    def create_daily_issues_chart(self, daily_data: pd.DataFrame, project_name: str):
        """Создать график ежедневных задач"""
        plt.figure(figsize=(14, 8))

        # Ежедневные значения
        plt.subplot(2, 1, 1)
        plt.plot(daily_data.index, daily_data['created'], label='Created Tasks', marker='o', linewidth=2)
        plt.plot(daily_data.index, daily_data['resolved'], label='Resolved Tasks', marker='s', linewidth=2)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Number of Tasks', fontsize=12)
        plt.title(f'Daily Created and Resolved Tasks\nProject: {project_name}',
                  fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)

        # Накопительные итоги
        plt.subplot(2, 1, 2)
        plt.plot(daily_data.index, daily_data['created_cumulative'],
                 label='Cumulative Created', linewidth=2)
        plt.plot(daily_data.index, daily_data['resolved_cumulative'],
                 label='Cumulative Resolved', linewidth=2)
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Cumulative Number of Tasks', fontsize=12)
        plt.title('Cumulative Tasks Over Time', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)

        plt.tight_layout()
        filename = os.path.join(self.output_dir, "daily_issues_chart.png")
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        self.logger.info(f"График ежедневных задач сохранен: {filename}")

    def create_user_statistics_chart(self, user_stats: List[Tuple[str, int, int, int]], project_name: str):
        """Создать график статистики пользователей"""
        if not user_stats:
            self.logger.warning("Нет данных для графика статистики пользователей")
            return

        users = [stat[0] for stat in user_stats]
        reporter_counts = [stat[1] for stat in user_stats]
        assignee_counts = [stat[2] for stat in user_stats]

        plt.figure(figsize=(12, 8))
        y_pos = np.arange(len(users))

        plt.barh(y_pos - 0.2, reporter_counts, 0.4, label='Reporter', alpha=0.8)
        plt.barh(y_pos + 0.2, assignee_counts, 0.4, label='Assignee', alpha=0.8)

        plt.ylabel('Users', fontsize=12)
        plt.xlabel('Number of Tasks', fontsize=12)
        plt.title(f'User Statistics (Top-30)\nProject: {project_name}',
                  fontsize=14, fontweight='bold')
        plt.yticks(y_pos, users)
        plt.legend()
        plt.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()

        filename = os.path.join(self.output_dir, "user_statistics_chart.png")
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        self.logger.info(f"График статистики пользователей сохранен: {filename}")

    def create_worklog_histogram(self, worklog_times: List[float], project_name: str):
        """Создать гистограмму залогированного времени"""
        if not worklog_times:
            self.logger.warning("Нет данных для гистограммы worklog")
            return

        plt.figure(figsize=(12, 8))

        # Фильтруем выбросы
        threshold = np.percentile(worklog_times, 95)
        filtered_times = [t for t in worklog_times if t <= threshold]

        plt.hist(filtered_times, bins=50, alpha=0.7, color='lightgreen', edgecolor='black')
        plt.xlabel('Logged Time (hours)', fontsize=12)
        plt.ylabel('Number of Tasks', fontsize=12)
        plt.title(f'Worklog Time Histogram\nProject: {project_name}',
                  fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)

        if filtered_times:
            mean_time = np.mean(filtered_times)
            median_time = np.median(filtered_times)
            plt.axvline(mean_time, color='red', linestyle='--', label=f'Mean: {mean_time:.1f} hours')
            plt.axvline(median_time, color='green', linestyle='--', label=f'Median: {median_time:.1f} hours')
            plt.legend()

        plt.tight_layout()
        filename = os.path.join(self.output_dir, "worklog_histogram.png")
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        self.logger.info(f"Гистограмма worklog сохранена: {filename}")

    def create_priority_chart(self, priority_dist: Dict[str, int], project_name: str):
        """Создать график распределения по приоритетам"""
        plt.figure(figsize=(10, 8))

        priorities = list(priority_dist.keys())
        counts = list(priority_dist.values())

        plt.bar(priorities, counts, alpha=0.7, color='orange', edgecolor='black')
        plt.xlabel('Priority', fontsize=12)
        plt.ylabel('Number of Tasks', fontsize=12)
        plt.title(f'Priority Distribution\nProject: {project_name}',
                  fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')

        # Добавляем значения на столбцы
        for i, count in enumerate(counts):
            plt.text(i, count + 0.1, str(count), ha='center', va='bottom')

        plt.tight_layout()
        filename = os.path.join(self.output_dir, "priority_distribution.png")
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        self.logger.info(f"График приоритетов сохранен: {filename}")