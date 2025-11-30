import requests
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from src.config import Config


class JiraClient:
    """Клиент для взаимодействия с JIRA REST API"""

    def __init__(self, config: Config):
        self.config = config
        jira_config = config.get_jira_config()
        self.base_url = jira_config.get('base_url', 'https://issues.apache.org/jira')
        self.project_key = jira_config.get('project_key', 'KAFKA')
        self.timeout = jira_config.get('timeout', 30)
        self.session = requests.Session()
        self.logger = logging.getLogger(__name__)

    def _make_request(self, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить запрос к JIRA API"""
        url = f"{self.base_url}/rest/api/2/{endpoint}"

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Ошибка запроса к JIRA API: {e}")
            raise

    def get_closed_issues(self, max_results: int = 1000) -> List[Dict[str, Any]]:
        """Получить список закрытых задач проекта"""
        jql = f'project = "{self.project_key}" AND status = Closed'

        params = {
            'jql': jql,
            'maxResults': max_results,
            'fields': 'key,created,resolutiondate,status,reporter,assignee,priority,summary,worklog,updated',
            'expand': 'changelog'
        }

        self.logger.info(f"Запрос задач по JQL: {jql}")
        data = self._make_request('search', params)

        issues = data.get('issues', [])
        self.logger.info(f"Получено {len(issues)} закрытых задач")
        return issues

    def get_all_issues(self, max_results: int = 1000) -> List[Dict[str, Any]]:
        """Получить все задачи проекта (для анализа создания/закрытия)"""
        jql = f'project = "{self.project_key}" ORDER BY created DESC'

        params = {
            'jql': jql,
            'maxResults': max_results,
            'fields': 'key,created,resolutiondate,status,reporter,assignee,priority,summary',
            'expand': 'changelog'
        }

        data = self._make_request('search', params)
        issues = data.get('issues', [])
        self.logger.info(f"Получено {len(issues)} всех задач")
        return issues

    def get_issues_with_worklogs(self, max_results: int = 500) -> List[Dict[str, Any]]:
        """Получить задачи с worklog данными"""
        jql = f'project = "{self.project_key}" AND worklogDate >= "2020-01-01"'

        params = {
            'jql': jql,
            'maxResults': max_results,
            'fields': 'key,created,resolutiondate,status,reporter,assignee,priority,summary,worklog',
            'expand': 'worklog'
        }

        self.logger.info(f"Запрос задач с worklog по JQL: {jql}")
        data = self._make_request('search', params)

        issues = data.get('issues', [])
        self.logger.info(f"Получено {len(issues)} задач с worklog")
        return issues