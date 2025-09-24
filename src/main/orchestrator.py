import argparse
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any

from src.main.config import Config
from src.main.api_client import ApiClient
from src.main.report_parser import ReportParser
from src.main.llm_handler import LLMHandler
from src.main.git_handler import GitHandler
from src.main.notification import Notification

# In a real-world application, this mapping would come from a configuration file,
# a database, or a service discovery mechanism.
IMAGE_TO_REPO_MAPPING = {
    "my-company/my-app-image": "https://github.com/my-company/my-app-repo",
    # Add other image-to-repo mappings here
}

def get_repo_url_for_image(image_name: str) -> str:
    """Maps a container image name to its source code repository URL."""
    url = IMAGE_TO_REPO_MAPPING.get(image_name)
    if not url:
        raise ValueError(f"No repository URL mapping found for image: '{image_name}'")
    return url

def process_cve(cve_data: Dict[str, Any], handlers: Dict[str, Any]):
    """
    Defines the complete workflow for processing and remediating a single CVE.
    This function is designed to be executed in a concurrent thread pool.
    """
    cve_id = cve_data.get("cve_id", "UnknownCVE")
    repo_name = "UnknownRepo"
    pr_url = None

    try:
        print(f"[{cve_id}] Starting remediation process...")

        report_parser = handlers["report_parser"]
        llm_handler = handlers["llm_handler"]
        git_handler = handlers["git_handler"]
        notification = handlers["notification"]

        repo_url = get_repo_url_for_image(cve_data['image_name'])
        repo_name = git_handler.get_repo_name_from_url(repo_url)

        prompt = report_parser.create_llm_prompt(cve_data)
        remediation_command = llm_handler.get_remediation_suggestion(prompt)
        print(f"[{cve_id}] AI-suggested fix for {repo_name}: {remediation_command}")

        with tempfile.TemporaryDirectory() as temp_dir:
            local_repo_path = os.path.join(temp_dir, repo_name.split('/')[1])
            repo = git_handler.clone_repo(repo_url, local_repo_path)

            branch_name = f"fix/cve-{cve_id}"
            git_handler.create_branch(repo, branch_name)
            git_handler.apply_changes(local_repo_path, remediation_command, cve_data)

            commit_message = f"fix(security): Remediate {cve_id} for {cve_data['package_name']}"
            pushed = git_handler.commit_and_push_changes(repo, branch_name, commit_message)

            if not pushed:
                print(f"[{cve_id}] No changes were detected. Skipping PR creation.")
                return

            pr_title = f"fix(security): Remediate {cve_id} ({cve_data['package_name']})"
            pr_body = f"This PR was automatically generated to remediate CVE: **{cve_id}**\n\n**Vulnerability Details:**\n- **Severity:** {cve_data['severity']}\n- **Affected Package:** `{cve_data['package_name']}`\n- **Current Version:** `{cve_data['installed_version']}`\n- **Recommended Fix Version:** `{cve_data['fixed_version']}`"
            pr_url = git_handler.create_pull_request(repo_name, branch_name, pr_title, pr_body)

            print(f"[{cve_id}] Successfully created pull request: {pr_url}")
            notification.send_slack_notification(cve_id, repo_name, pr_url, success=True)

    except Exception as e:
        error_message = str(e)
        print(f"[{cve_id}] Failed to process CVE. Error: {error_message}")
        notification.send_slack_notification(cve_id, repo_name, pr_url, success=False, error_message=error_message)

def main():
    parser = argparse.ArgumentParser(description="AI-Powered CVE Remediation Framework.")
    parser.add_argument("--product", required=True, help="The product name to scan.")
    parser.add_argument("--version", required=True, help="The product version to scan.")
    parser.add_argument("--timestamp", help="Optional timestamp for the scan.")
    parser.add_argument("--max-workers", type=int, default=4, help="Max concurrent threads.")
    args = parser.parse_args()

    try:
        Config.validate()

        handlers = {
            "api_client": ApiClient(),
            "report_parser": ReportParser(),
            "llm_handler": LLMHandler(),
            "git_handler": GitHandler(),
            "notification": Notification(),
        }

        print(f"Fetching scan report for {args.product}:{args.version}...")
        report = handlers["api_client"].fetch_scan_report(args.product, args.version, args.timestamp)
        vulnerabilities = handlers["report_parser"].parse_report(report)

        if not vulnerabilities:
            print("No vulnerabilities found to remediate.")
            return

        print(f"Found {len(vulnerabilities)} vulnerabilities. Starting remediation process...")
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = [executor.submit(process_cve, v, handlers) for v in vulnerabilities]
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    print(f"A thread generated an unhandled exception: {e}")

    except Exception as e:
        print(f"A critical error occurred in the orchestrator: {e}")
        # Optionally send a high-level failure notification
        # notification = Notification()
        # notification.send_slack_notification("Orchestrator Failure", "N/A", None, False, str(e))

if __name__ == "__main__":
    main()
