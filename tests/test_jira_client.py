import unittest
from unittest.mock import Mock, patch
from src.jira_client import JiraClient
from src.config import Config


class TestJiraClient(unittest.TestCase):

    def setUp(self):
        self.config = Mock(spec=Config)
        jira_config = {'base_url': 'https://test.jira.com', 'project_key': 'TEST'}
        self.config.get_jira_config.return_value = jira_config
        self.client = JiraClient(self.config)

    @patch('src.jira_client.requests.Session.get')
    def test_make_request_success(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {'key': 'value'}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = self.client._make_request('test')
        self.assertEqual(result, {'key': 'value'})


if __name__ == '__main__':
    unittest.main()