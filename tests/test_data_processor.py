import unittest
from datetime import datetime, timedelta
from src.data_processor import DataProcessor


class TestDataProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = DataProcessor()
        self.sample_issues = [
            {
                'fields': {
                    'created': '2023-01-01T10:00:00.000+0000',
                    'resolutiondate': '2023-01-05T10:00:00.000+0000',
                    'reporter': {'displayName': 'User1'},
                    'assignee': {'displayName': 'User2'},
                    'priority': {'name': 'High'}
                }
            }
        ]

    def test_calculate_open_time(self):
        open_times = self.processor.calculate_open_time(self.sample_issues)
        self.assertEqual(len(open_times), 1)
        self.assertAlmostEqual(open_times[0], 4.0, places=1)

    def test_calculate_priority_distribution(self):
        dist = self.processor.calculate_priority_distribution(self.sample_issues)
        self.assertEqual(dist['High'], 1)

    def test_empty_issues(self):
        open_times = self.processor.calculate_open_time([])
        self.assertEqual(open_times, [])


if __name__ == '__main__':
    unittest.main()