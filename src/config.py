import yaml
import os
from typing import Dict, Any


class Config:
    """Класс для управления конфигурацией приложения"""

    def __init__(self, config_path: str = None):
        # Определяем путь к конфигурации
        if config_path is None:
            # Получаем корневую директорию проекта
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)
            self.config_path = os.path.join(project_root, 'config', 'config.yaml')
        else:
            self.config_path = config_path

        print(f"🔧 Config path: {self.config_path}")
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Загрузка конфигурации из YAML файла"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            # Создаем конфигурацию по умолчанию
            default_config = {
                'jira': {
                    'base_url': 'https://issues.apache.org/jira',
                    'project_key': 'KAFKA',
                    'timeout': 30
                },
                'analytics': {
                    'max_results': 1000,
                    'top_users_count': 30
                },
                'visualization': {
                    'output_dir': 'output',
                    'dpi': 300
                }
            }
            print(f"⚠️  Конфигурационный файл не найден. Используются значения по умолчанию.")
            return default_config
        except yaml.YAMLError as e:
            raise Exception(f"Ошибка парсинга YAML: {e}")

    def get_jira_config(self) -> Dict[str, Any]:
        """Получить конфигурацию JIRA"""
        return self._config.get('jira', {})

    def get_analytics_config(self) -> Dict[str, Any]:
        """Получить конфигурацию аналитики"""
        return self._config.get('analytics', {})

    def get_visualization_config(self) -> Dict[str, Any]:
        """Получить конфигурацию визуализации"""
        return self._config.get('visualization', {})