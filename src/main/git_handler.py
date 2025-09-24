import os
import re
import shutil
import subprocess
from git import Repo, GitCommandError
from github import Auth, Github, GithubException
from src.main.config import Config
from typing import Dict, Any

class GitHandler:
    """
    Handles all Git and GitHub operations.
    """

    def __init__(self):
        self.token = Config.GIT_ACCESS_TOKEN
        if not self.token:
            raise ValueError("GIT_ACCESS_TOKEN must be set in the environment.")
        auth = Auth.Token(self.token)
        self.github = Github(auth=auth)

    def clone_repo(self, repo_url: str, local_path: str) -> Repo:
        """
        Clones a Git repository to a local path.
        """
        if os.path.exists(local_path):
            shutil.rmtree(local_path)

        # Authenticate using the token in the URL
        authenticated_url = repo_url.replace("https://", f"https://oauth2:{self.token}@")

        try:
            repo = Repo.clone_from(authenticated_url, local_path)
            return repo
        except GitCommandError as e:
            print(f"Error cloning repository {repo_url}: {e}")
            raise

    def create_branch(self, repo: Repo, branch_name: str):
        """
        Creates a new branch from the latest version of main.
        """
        try:
            repo.remotes.origin.fetch()
            repo.heads.main.checkout()
            repo.remotes.origin.pull()

            new_branch = repo.create_head(branch_name)
            new_branch.checkout()
        except GitCommandError as e:
            print(f"Error creating branch {branch_name}: {e}")
            raise

    def apply_changes(self, repo_path: str, remediation_command: str, cve_data: Dict[str, Any]):
        """
        Applies the remediation command to the repository.
        """
        # This is a critical part and needs careful implementation.
        # For now, we handle two cases: Dockerfile `RUN` commands and `sed` commands.

        if remediation_command.strip().upper().startswith("RUN"):
            dockerfile_path = os.path.join(repo_path, "Dockerfile")
            if os.path.exists(dockerfile_path):
                with open(dockerfile_path, "a") as f:
                    f.write(f"\n# Remediate {cve_data['cve_id']}\n")
                    f.write(f"{remediation_command}\n")
            else:
                raise FileNotFoundError("Dockerfile not found in the repository to apply changes.")

        elif remediation_command.strip().startswith("sed"):
            # WARNING: Running shell commands from an LLM is a significant security risk.
            # In a production environment, this must be sandboxed and validated.
            try:
                result = subprocess.run(
                    remediation_command,
                    shell=True,
                    check=True,
                    cwd=repo_path,
                    capture_output=True,
                    text=True
                )
                print(f"Applied changes with command: {remediation_command}\nOutput:\n{result.stdout}")
            except subprocess.CalledProcessError as e:
                print(f"Error applying changes with command '{remediation_command}':\n{e.stderr}")
                raise
        else:
            raise ValueError(f"Unsupported remediation command type: {remediation_command}")

    def commit_and_push_changes(self, repo: Repo, branch_name: str, commit_message: str) -> bool:
        """
        Commits changes and pushes the branch to the remote.
        Returns True if changes were pushed, False otherwise.
        """
        try:
            repo.git.add(A=True)
            if not repo.is_dirty(untracked_files=True):
                print("No changes to commit.")
                return False

            repo.index.commit(commit_message)
            origin = repo.remote(name="origin")
            origin.push(refspec=f"{branch_name}:{branch_name}")
            return True
        except GitCommandError as e:
            print(f"Error committing or pushing changes: {e}")
            raise

    def create_pull_request(self, repo_name: str, branch_name: str, title: str, body: str) -> str:
        """
        Creates a pull request on GitHub.
        """
        try:
            gh_repo = self.github.get_repo(repo_name)
            pr = gh_repo.create_pull(
                title=title,
                body=body,
                head=branch_name,
                base="main" # Assuming 'main' is the default branch
            )
            return pr.html_url
        except GithubException as e:
            print(f"Error creating pull request for {repo_name}: {e}")
            # Check if a PR already exists
            if e.status == 422 and "A pull request already exists" in str(e.data):
                print("A pull request for this branch already exists.")
                # You might want to return the existing PR URL here if possible
                return "PR already exists"
            raise

    @staticmethod
    def get_repo_name_from_url(repo_url: str) -> str:
        """
        Extracts the 'owner/repo' string from a git URL.
        """
        match = re.search(r'github\.com[/:]([\w-]+/[\w.-]+?)(\.git)?$', repo_url)
        if match:
            return match.group(1).replace('.git', '')
        raise ValueError(f"Could not extract 'owner/repo' from URL: {repo_url}")
