import unittest
from src.main.report_parser import ReportParser

class TestReportParser(unittest.TestCase):

    def setUp(self):
        self.parser = ReportParser()
        self.sample_report = {
            "vulnerabilities": [
                {
                    "cve_id": "CVE-2023-12345",
                    "severity": "HIGH",
                    "package_name": "openssl",
                    "installed_version": "1.1.1k",
                    "fixed_version": "1.1.1l",
                    "image_name": "my-image",
                    "image_tag": "latest",
                    "component": {"name": "debian"},
                    "description": "A sample vulnerability."
                },
                {
                    "cve_id": "CVE-2023-67890",
                    "severity": "CRITICAL",
                    "package_name": "log4j",
                    "installed_version": "2.14.0",
                    "image_name": "my-app",
                    # Missing fixed_version and other keys
                }
            ]
        }
        self.malformed_report = {
            "vulnerabilities": [
                {"severity": "LOW", "package_name": "some-lib"}
            ]
        }

    def test_parse_report_success(self):
        parsed = self.parser.parse_report(self.sample_report)
        self.assertEqual(len(parsed), 2)

        # Test first vulnerability
        self.assertEqual(parsed[0]["cve_id"], "CVE-2023-12345")
        self.assertEqual(parsed[0]["fixed_version"], "1.1.1l")

        # Test second vulnerability (with missing keys)
        self.assertEqual(parsed[1]["cve_id"], "CVE-2023-67890")
        self.assertEqual(parsed[1]["fixed_version"], "N/A") # Check default value

    def test_parse_report_malformed(self):
        # Malformed entries should be skipped
        parsed = self.parser.parse_report(self.malformed_report)
        self.assertEqual(len(parsed), 0)

    def test_parse_report_empty(self):
        parsed = self.parser.parse_report({"vulnerabilities": []})
        self.assertEqual(len(parsed), 0)
        parsed = self.parser.parse_report({})
        self.assertEqual(len(parsed), 0)

    def test_create_llm_prompt(self):
        cve_data = {
            "cve_id": "CVE-2023-12345",
            "severity": "HIGH",
            "package_name": "openssl",
            "installed_version": "1.1.1k",
            "fixed_version": "1.1.1l",
            "image_name": "my-image",
            "image_tag": "latest",
            "component": {"name": "debian"},
            "description": "A sample vulnerability."
        }
        prompt = self.parser.create_llm_prompt(cve_data)

        self.assertIn("CVE-2023-12345", prompt)
        self.assertIn("openssl", prompt)
        self.assertIn("1.1.1k", prompt)
        self.assertIn("1.1.1l", prompt)
        # Check for specific instruction based on component
        self.assertIn("RUN apt-get update && apt-get install --only-upgrade -y openssl", prompt)

if __name__ == '__main__':
    unittest.main()
