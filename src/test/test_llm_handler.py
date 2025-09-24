import unittest
from unittest.mock import patch, MagicMock

import os
os.environ['SCAN_API_URL'] = 'https://fake-api.com'
os.environ['SCAN_API_TOKEN'] = 'fake-token'
os.environ['GIT_ACCESS_TOKEN'] = 'fake-token'
os.environ['LLM_API_KEY'] = 'fake-key'
os.environ['SLACK_WEBHOOK_URL'] = 'https://fake-webhook.com'

from src.main.llm_handler import LLMHandler
from openai import OpenAIError

@patch('src.main.llm_handler.Config')
class TestLLMHandler(unittest.TestCase):

    @patch('src.main.llm_handler.OpenAI')
    def test_get_remediation_suggestion_success(self, MockOpenAI, MockConfig):
        MockConfig.LLM_API_KEY = 'fake-key'
        handler = LLMHandler()

        mock_client = MockOpenAI.return_value
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = "RUN apt-get update"
        mock_client.chat.completions.create.return_value = mock_completion

        suggestion = handler.get_remediation_suggestion("A test prompt")
        self.assertEqual(suggestion, "RUN apt-get update")
        mock_client.chat.completions.create.assert_called_once()

    @patch('src.main.llm_handler.OpenAI')
    def test_get_remediation_suggestion_with_backticks(self, MockOpenAI, MockConfig):
        MockConfig.LLM_API_KEY = 'fake-key'
        handler = LLMHandler()

        mock_client = MockOpenAI.return_value
        mock_completion = MagicMock()
        mock_completion.choices = [MagicMock()]
        mock_completion.choices[0].message.content = "`RUN command`"
        mock_client.chat.completions.create.return_value = mock_completion

        suggestion = handler.get_remediation_suggestion("A test prompt")
        self.assertEqual(suggestion, "RUN command")

    @patch('src.main.llm_handler.OpenAI')
    def test_get_remediation_suggestion_api_error(self, MockOpenAI, MockConfig):
        MockConfig.LLM_API_KEY = 'fake-key'
        handler = LLMHandler()

        mock_client = MockOpenAI.return_value
        mock_client.chat.completions.create.side_effect = OpenAIError("API Error")

        with self.assertRaises(OpenAIError):
            handler.get_remediation_suggestion("A test prompt")

    def test_init_missing_key(self, MockConfig):
        MockConfig.LLM_API_KEY = ''
        with self.assertRaises(ValueError):
            LLMHandler()

if __name__ == '__main__':
    unittest.main()
