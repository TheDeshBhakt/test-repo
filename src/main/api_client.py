import requests
from requests.exceptions import RequestException
from src.main.config import Config

class ApiClient:
    """
    A client for interacting with the vulnerability scanning API.
    """

    def __init__(self):
        """
        Initializes the ApiClient with configuration from the Config class.
        """
        self.base_url = Config.SCAN_API_URL
        self.token = Config.SCAN_API_TOKEN
        if not self.base_url or not self.token:
            raise ValueError("SCAN_API_URL and SCAN_API_TOKEN must be set in the environment.")

        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def fetch_scan_report(self, product: str, version: str, timestamp: str = None) -> dict:
        """
        Fetches the scan report for a given product and version.

        Args:
            product: The name of the product.
            version: The version of the product.
            timestamp: The timestamp of the scan (optional).

        Returns:
            A dictionary containing the scan report data.

        Raises:
            RequestException: If the API request fails.
        """
        # Assuming an endpoint structure, this may need to be adjusted
        endpoint = f"{self.base_url.rstrip('/')}/v1/scan-reports"

        params = {
            "product": product,
            "version": version,
        }
        if timestamp:
            params["timestamp"] = timestamp

        try:
            response = requests.get(endpoint, headers=self.headers, params=params, timeout=60)
            response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
            return response.json()
        except RequestException as e:
            # In a real application, you'd want to log this error.
            print(f"Failed to fetch scan report for {product}:{version}. Error: {e}")
            raise
