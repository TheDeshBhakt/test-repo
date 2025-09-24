from slack_sdk.webhook import WebhookClient
from slack_sdk.errors import SlackApiError
from src.main.config import Config

class Notification:
    """
    Handles sending notifications to Slack.
    """

    def __init__(self):
        """
        Initializes the Notification service with the Slack webhook URL.
        """
        self.webhook_url = Config.SLACK_WEBHOOK_URL
        if not self.webhook_url:
            raise ValueError("SLACK_WEBHOOK_URL must be set in the environment.")

        self.webhook = WebhookClient(self.webhook_url)

    def send_slack_notification(self, cve_id: str, repo_name: str, pr_url: str, success: bool, error_message: str = None):
        """
        Sends a formatted notification to a Slack channel.

        Args:
            cve_id: The CVE identifier.
            repo_name: The name of the repository that was modified.
            pr_url: The URL to the pull request. Can be None if failed.
            success: Boolean indicating if the remediation was successful.
            error_message: An optional error message if the process failed.
        """
        if success:
            title = f":white_check_mark: Successfully Remediated CVE: {cve_id}"
            color = "#2ECC71"  # Green
            pr_link_text = f"<{pr_url}|View Pull Request>" if pr_url else "No PR URL"
        else:
            title = f":x: Failed to Remediate CVE: {cve_id}"
            color = "#E74C3C"  # Red
            pr_link_text = "N/A"

        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": title,
                    "emoji": True
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Repository:*\n`{repo_name}`"},
                    {"type": "mrkdwn", "text": f"*Pull Request:*\n{pr_link_text}"}
                ]
            }
        ]

        if not success and error_message:
            blocks.append({"type": "divider"})
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Error Details:*\n```{error_message}```"
                }
            })

        try:
            response = self.webhook.send(
                text=f"CVE Remediation Status: {cve_id}",  # Fallback for notifications
                blocks=blocks
            )
            if response.status_code != 200:
                print(f"Error sending Slack notification. Status: {response.status_code}, Body: {response.body}")

        except SlackApiError as e:
            print(f"Error sending Slack notification: {e.response['error']}")
        except Exception as e:
            print(f"An unexpected error occurred while sending notification: {e}")
