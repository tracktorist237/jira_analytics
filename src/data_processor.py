import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict
import re


class DataProcessor:
    """Класс для обработки и анализа данных JIRA"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def _parse_jira_date(self, date_string: str) -> datetime:
        """Парсинг даты из формата JIRA"""
        if not date_string:
            return None

        try:
            # Убираем миллисекунды и временную зону для упрощения
            date_string = date_string.split('.')[0]  # Убираем миллисекунды
            date_string = date_string.replace('Z', '+00:00')  # Заменяем Z на временную зону

            # Парсим стандартный ISO формат
            return datetime.fromisoformat(date_string)
        except ValueError as e:
            # Если стандартный парсинг не сработал, пробуем альтернативные форматы
            try:
                # Формат: 2025-10-14T03:09:11.000+0000
                if '+' in date_string:
                    date_part, timezone_part = date_string.split('+')
                    date_part = date_part.split('.')[0]  # Убираем миллисекунды
                    return datetime.fromisoformat(f"{date_part}+{timezone_part}:00")
                else:
                    # Формат без временной зоны
                    date_part = date_string.split('.')[0]
                    return datetime.fromisoformat(date_part)
            except ValueError:
                self.logger.warning(f"Не удалось распарсить дату: {date_string}, ошибка: {e}")
                return None

    def calculate_open_time(self, issues: List[Dict[str, Any]]) -> List[float]:
        """Рассчитать время в открытом состоянии для задач (в днях)"""
        open_times = []

        for issue in issues:
            fields = issue.get('fields', {})
            created_str = fields.get('created')
            resolved_str = fields.get('resolutiondate')

            if created_str and resolved_str:
                created = self._parse_jira_date(created_str)
                resolved = self._parse_jira_date(resolved_str)

                if created and resolved:
                    open_days = (resolved - created).total_seconds() / (24 * 3600)
                    open_times.append(open_days)
                else:
                    self.logger.debug(f"Пропущена задача {issue.get('key')} из-за ошибки парсинга дат")

        self.logger.info(f"Рассчитано время для {len(open_times)} задач")
        return open_times

    def calculate_state_times(self, issues: List[Dict[str, Any]]) -> Dict[str, List[float]]:
        """Рассчитать время в каждом состоянии для задач"""
        state_times = defaultdict(list)
        processed_issues = 0

        for issue in issues:
            changelog = issue.get('changelog', {})
            if not changelog:
                changelog = {'histories': []}

            histories = changelog.get('histories', [])
            fields = issue.get('fields', {})

            created_str = fields.get('created')
            resolved_str = fields.get('resolutiondate')

            if not created_str or not resolved_str:
                continue

            created = self._parse_jira_date(created_str)
            resolved = self._parse_jira_date(resolved_str)

            if not created or not resolved:
                continue

            # Собираем историю изменений статусов
            status_changes = []
            current_status = None
            current_time = created

            for history in histories:
                created_time = self._parse_jira_date(history.get('created'))
                if not created_time:
                    continue

                for item in history.get('items', []):
                    if item.get('field') == 'status':
                        from_status = item.get('fromString')
                        to_status = item.get('toString')

                        if from_status and to_status:
                            status_changes.append({
                                'timestamp': created_time,
                                'from_status': from_status,
                                'to_status': to_status
                            })

            # Сортируем по времени
            status_changes.sort(key=lambda x: x['timestamp'])

            # Рассчитываем время в каждом статусе
            current_time = created
            for change in status_changes:
                if current_time < change['timestamp']:
                    status_duration = (change['timestamp'] - current_time).total_seconds() / (24 * 3600)
                    if current_status:
                        state_times[current_status].append(status_duration)

                current_status = change['to_status']
                current_time = change['timestamp']

            # Добавляем время в последнем статусе до закрытия
            if current_status and current_time < resolved:
                last_status_duration = (resolved - current_time).total_seconds() / (24 * 3600)
                state_times[current_status].append(last_status_duration)

            processed_issues += 1

        self.logger.info(f"Обработано {processed_issues} задач для анализа состояний")
        return dict(state_times)

    def calculate_daily_issues(self, issues: List[Dict[str, Any]]) -> pd.DataFrame:
        """Рассчитать ежедневную статистику по задачам"""
        daily_data = defaultdict(lambda: {'created': 0, 'resolved': 0})

        for issue in issues:
            fields = issue.get('fields', {})
            created_str = fields.get('created')
            resolved_str = fields.get('resolutiondate')

            if created_str:
                created_date = self._parse_jira_date(created_str)
                if created_date:
                    created_date = created_date.date()
                    daily_data[created_date]['created'] += 1

            if resolved_str:
                resolved_date = self._parse_jira_date(resolved_str)
                if resolved_date:
                    resolved_date = resolved_date.date()
                    daily_data[resolved_date]['resolved'] += 1

        if not daily_data:
            self.logger.warning("Нет данных для ежедневной статистики")
            return pd.DataFrame()

        # Создаем DataFrame и сортируем по дате
        df = pd.DataFrame.from_dict(daily_data, orient='index')
        df.index = pd.to_datetime(df.index)
        df = df.sort_index()

        # Рассчитываем накопительные итоги
        df['created_cumulative'] = df['created'].cumsum()
        df['resolved_cumulative'] = df['resolved'].cumsum()

        self.logger.info(f"Собрана ежедневная статистика за {len(df)} дней")
        return df

    def calculate_user_statistics(self, issues: List[Dict[str, Any]]) -> List[Tuple[str, int, int]]:
        """Рассчитать статистику по пользователям"""
        user_stats = defaultdict(lambda: {'reporter': 0, 'assignee': 0})

        for issue in issues:
            fields = issue.get('fields', {})
            reporter = fields.get('reporter')
            assignee = fields.get('assignee')

            if reporter and isinstance(reporter, dict):
                reporter_name = reporter.get('displayName', 'Unknown')
                user_stats[reporter_name]['reporter'] += 1
            elif reporter:
                user_stats[str(reporter)]['reporter'] += 1

            if assignee and isinstance(assignee, dict):
                assignee_name = assignee.get('displayName', 'Unassigned')
                user_stats[assignee_name]['assignee'] += 1
            elif assignee:
                user_stats[str(assignee)]['assignee'] += 1
            else:
                user_stats['Unassigned']['assignee'] += 1

        # Преобразуем в список и сортируем по общему количеству задач
        result = []
        for user, stats in user_stats.items():
            total_tasks = stats['reporter'] + stats['assignee']
            result.append((user, stats['reporter'], stats['assignee'], total_tasks))

        top_users = sorted(result, key=lambda x: x[3], reverse=True)[:30]
        self.logger.info(f"Рассчитана статистика для {len(user_stats)} пользователей")
        return top_users

    def calculate_worklog_time(self, issues: List[Dict[str, Any]]) -> List[float]:
        """Рассчитать залогированное время для задач (в часах)"""
        worklog_times = []

        for issue in issues:
            fields = issue.get('fields', {})
            worklogs = fields.get('worklog', {})

            if worklogs and 'worklogs' in worklogs:
                worklog_list = worklogs['worklogs']
            else:
                worklog_list = []

            total_seconds = sum(worklog.get('timeSpentSeconds', 0) for worklog in worklog_list)
            if total_seconds > 0:
                worklog_hours = total_seconds / 3600
                worklog_times.append(worklog_hours)

        self.logger.info(f"Найдено {len(worklog_times)} задач с worklog")
        return worklog_times

    def calculate_priority_distribution(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Рассчитать распределение задач по приоритетам"""
        priority_dist = defaultdict(int)

        for issue in issues:
            fields = issue.get('fields', {})
            priority = fields.get('priority')
            if priority and isinstance(priority, dict):
                priority_name = priority.get('name', 'Unknown')
                priority_dist[priority_name] += 1
            else:
                priority_dist['Not Set'] += 1

        self.logger.info(f"Распределение по {len(priority_dist)} приоритетам")
        return dict(priority_dist)