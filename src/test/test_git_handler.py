import unittest
from unittest.mock import patch, MagicMock, mock_open

import os
os.environ['SCAN_API_URL'] = 'https://fake-api.com'
os.environ['SCAN_API_TOKEN'] = 'fake-token'
os.environ['GIT_ACCESS_TOKEN'] = 'fake-token'
os.environ['LLM_API_KEY'] = 'fake-key'
os.environ['SLACK_WEBHOOK_URL'] = 'https://fake-webhook.com'

from src.main.git_handler import GitHandler
from github import GithubException

@patch('src.main.git_handler.Config')
class TestGitHandler(unittest.TestCase):

    def test_get_repo_name_from_url(self, MockConfig):
        self.assertEqual(
            GitHandler.get_repo_name_from_url("https://github.com/owner/repo.git"),
            "owner/repo"
        )
        self.assertEqual(
            GitHandler.get_repo_name_from_url("https://github.com/owner/repo"),
            "owner/repo"
        )
        with self.assertRaises(ValueError):
            GitHandler.get_repo_name_from_url("https://gitlab.com/owner/repo")

    @patch('src.main.git_handler.Repo.clone_from')
    @patch('os.path.exists', return_value=False)
    def test_clone_repo(self, mock_exists, mock_clone_from, MockConfig):
        MockConfig.GIT_ACCESS_TOKEN = 'fake-token'
        handler = GitHandler()
        handler.clone_repo("https://github.com/user/repo.git", "/tmp/repo")
        mock_clone_from.assert_called_once()
        called_url = mock_clone_from.call_args[0][0]
        self.assertIn("oauth2:fake-token@", called_url)

    @patch('subprocess.run')
    def test_apply_changes_sed(self, mock_run, MockConfig):
        MockConfig.GIT_ACCESS_TOKEN = 'fake-token'
        handler = GitHandler()
        handler.apply_changes("/tmp/repo", "sed -i 's/old/new/' file.txt", {})
        mock_run.assert_called_with(
            "sed -i 's/old/new/' file.txt",
            shell=True, check=True, cwd="/tmp/repo", capture_output=True, text=True
        )

    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', new_callable=mock_open)
    def test_apply_changes_dockerfile(self, mock_file, mock_exists, MockConfig):
        MockConfig.GIT_ACCESS_TOKEN = 'fake-token'
        handler = GitHandler()
        cve_data = {'cve_id': 'CVE-2023-TEST'}
        handler.apply_changes("/tmp/repo", "RUN apt-get update", cve_data)
        mock_file.assert_called_with("/tmp/repo/Dockerfile", "a")
        handle = mock_file()
        handle.write.assert_any_call("\n# Remediate CVE-2023-TEST\n")
        handle.write.assert_any_call("RUN apt-get update\n")

    @patch('src.main.git_handler.Github')
    def test_create_pull_request(self, MockGithub, MockConfig):
        MockConfig.GIT_ACCESS_TOKEN = 'fake-token'
        handler = GitHandler()

        mock_gh = MockGithub.return_value
        mock_repo = MagicMock()
        mock_gh.get_repo.return_value = mock_repo
        mock_pr = MagicMock()
        mock_pr.html_url = "https://github.com/user/repo/pull/1"
        mock_repo.create_pull.return_value = mock_pr

        url = handler.create_pull_request("user/repo", "fix/branch", "Test PR", "This is a test.")
        self.assertEqual(url, "https://github.com/user/repo/pull/1")
        mock_repo.create_pull.assert_called_with(
            title="Test PR", body="This is a test.", head="fix/branch", base="main"
        )

    @patch('src.main.git_handler.Github')
    def test_create_pull_request_already_exists(self, MockGithub, MockConfig):
        MockConfig.GIT_ACCESS_TOKEN = 'fake-token'
        handler = GitHandler()

        mock_gh = MockGithub.return_value
        mock_repo = MagicMock()
        mock_gh.get_repo.return_value = mock_repo
        mock_repo.create_pull.side_effect = GithubException(
            status=422, data={"message": "A pull request already exists..."}
        )

        url = handler.create_pull_request("user/repo", "fix/branch", "Test PR", "This is a test.")
        self.assertEqual(url, "PR already exists")

if __name__ == '__main__':
    unittest.main()
