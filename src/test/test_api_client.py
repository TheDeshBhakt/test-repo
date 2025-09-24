import unittest
from unittest.mock import patch, MagicMock
from requests.exceptions import RequestException, HTTPError

# Set dummy environment variables before importing the modules
import os
os.environ['SCAN_API_URL'] = 'https://fake-api.com'
os.environ['SCAN_API_TOKEN'] = 'fake-token'
os.environ['GIT_ACCESS_TOKEN'] = 'fake-token'
os.environ['LLM_API_KEY'] = 'fake-key'
os.environ['SLACK_WEBHOOK_URL'] = 'https://fake-webhook.com'

from src.main.api_client import ApiClient
from src.main.config import Config

class TestApiClient(unittest.TestCase):

    @patch('src.main.api_client.Config')
    def setUp(self, MockConfig):
        MockConfig.SCAN_API_URL = 'https://fake-api.com'
        MockConfig.SCAN_API_TOKEN = 'fake-token'
        self.client = ApiClient()

    @patch('requests.get')
    def test_fetch_scan_report_success(self, mock_get):
        # Configure the mock to return a successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": [1, 2, 3]}
        mock_get.return_value = mock_response

        # Call the method
        report = self.client.fetch_scan_report("my-product", "1.0")

        # Assertions
        self.assertEqual(report, {"status": "success", "data": [1, 2, 3]})
        mock_get.assert_called_once_with(
            f"{self.client.base_url.rstrip('/')}/v1/scan-reports",
            headers=self.client.headers,
            params={"product": "my-product", "version": "1.0"},
            timeout=60
        )

    @patch('requests.get')
    def test_fetch_scan_report_http_error(self, mock_get):
        # Configure the mock to simulate an HTTP error
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        # Assert that the correct exception is raised
        with self.assertRaises(HTTPError):
            self.client.fetch_scan_report("my-product", "1.0")

    @patch('requests.get')
    def test_fetch_scan_report_network_error(self, mock_get):
        # Configure the mock to simulate a network error
        mock_get.side_effect = RequestException("Connection Error")

        # Assert that the correct exception is raised
        with self.assertRaises(RequestException):
            self.client.fetch_scan_report("my-product", "1.0")

    @patch('src.main.api_client.Config')
    def test_init_missing_config(self, MockConfig):
        # Test that ApiClient raises an error if config is missing
        MockConfig.SCAN_API_URL = ''
        MockConfig.SCAN_API_TOKEN = 'fake-token'
        with self.assertRaises(ValueError):
            ApiClient()

if __name__ == '__main__':
    unittest.main()
