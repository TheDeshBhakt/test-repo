import json
from typing import Dict, List, Any

class ReportParser:
    """
    Parses vulnerability scan reports and creates prompts for AI agents.
    """

    def parse_report(self, report_json: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parses a JSON scan report to extract key vulnerability information.

        Args:
            report_json: The raw scan report in JSON format.

        Returns:
            A list of dictionaries, where each dictionary represents a parsed vulnerability.
        """
        parsed_vulnerabilities = []

        # Assuming the report contains a 'vulnerabilities' key with a list of findings
        vulnerabilities = report_json.get("vulnerabilities", [])

        for vuln in vulnerabilities:
            # Basic validation to ensure key fields are present
            required_keys = ["cve_id", "severity", "package_name", "installed_version", "image_name"]
            if not all(key in vuln for key in required_keys):
                continue # Or log a warning

            parsed_vulnerabilities.append({
                "cve_id": vuln.get("cve_id"),
                "severity": vuln.get("severity"),
                "package_name": vuln.get("package_name"),
                "installed_version": vuln.get("installed_version"),
                "fixed_version": vuln.get("fixed_version", "N/A"), # Not always available
                "image_name": vuln.get("image_name"),
                "image_tag": vuln.get("image_tag", "latest"),
                "component": vuln.get("component", {}),
                "description": vuln.get("description", "No description available."),
            })
        return parsed_vulnerabilities

    def create_llm_prompt(self, cve_data: Dict[str, Any]) -> str:
        """
        Creates a detailed prompt for the LLM based on parsed CVE data.

        Args:
            cve_data: A dictionary containing the data for a single CVE.

        Returns:
            A formatted string to be used as a prompt for the LLM.
        """

        # Determine the package manager for better instructions
        component_name = cve_data.get("component", {}).get("name", "").lower()
        if "debian" in component_name or "ubuntu" in component_name:
            package_manager_command = f"RUN apt-get update && apt-get install --only-upgrade -y {cve_data['package_name']}"
        elif "alpine" in component_name:
            package_manager_command = f"RUN apk add --upgrade {cve_data['package_name']}"
        else:
            # Generic fallback
            package_manager_command = f"RUN <package_manager> update {cve_data['package_name']}"

        prompt = f"""
You are an automated security engineer. Your task is to provide a single, executable command to remediate a CVE in a container image.

**Vulnerability Details:**
- CVE ID: {cve_data['cve_id']}
- Severity: {cve_data['severity']}
- Image: {cve_data['image_name']}:{cve_data['image_tag']}
- Affected Package: {cve_data['package_name']}
- Current Version: {cve_data['installed_version']}
- Recommended Fix Version: {cve_data['fixed_version']}
- Description: {cve_data['description']}

**Instructions:**
Based on the details provided, generate a single-line command for a Dockerfile to remediate this vulnerability.

- If a `fixed_version` is available, the package should be updated to that version or later.
- If the vulnerability is in an OS package, use the appropriate package manager (e.g., apt, apk).
- If this is an application dependency (e.g., pip, npm), assume the command will be run in a context where it modifies the project's dependency file (e.g., using `sed` on `requirements.txt`).

**Desired Output Format:**
Provide only the raw command. Do not include any explanations, markdown, or additional text.

**Example for OS package:**
{package_manager_command}

**Example for Python dependency:**
sed -i 's/{cve_data['package_name']}=={cve_data['installed_version']}/{cve_data['package_name']}>={cve_data['fixed_version']}/' requirements.txt

Your turn. Provide the command now.
"""
        return prompt.strip()
