import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """
    Configuration class for the application.

    This class loads environment variables from a .env file or the environment
    and makes them available as class attributes.
    """
    SCAN_API_URL = os.getenv("SCAN_API_URL")
    SCAN_API_TOKEN = os.getenv("SCAN_API_TOKEN")
    GIT_ACCESS_TOKEN = os.getenv("GIT_ACCESS_TOKEN")
    LLM_API_KEY = os.getenv("LLM_API_KEY")
    SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

    @staticmethod
    def validate():
        """
        Validates that all required environment variables are set.
        Raises an exception if any are missing.
        """
        required_vars = [
            "SCAN_API_URL",
            "SCAN_API_TOKEN",
            "GIT_ACCESS_TOKEN",
            "LLM_API_KEY",
            "SLACK_WEBHOOK_URL",
        ]
        missing_vars = [var for var in required_vars if not getattr(Config, var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
