# AI-Powered CVE Remediation Framework

This project is an AI-powered framework designed to automate the remediation of Common Vulnerabilities and Exposures (CVEs) in both third-party and in-house container images. The framework is built to be scalable, robust, and user-friendly, integrating seamlessly into a CI/CD pipeline.

## Features

- **Automated CVE Data Fetching**: Fetches container scan reports from a specified API based on product name, version, and timestamp.
- **Intelligent Parsing and Prompt Generation**: Parses the scan results and transforms them into detailed, actionable prompts for AI agents. Each prompt includes crucial information such as CVE ID, severity, affected package, version, image details, and component information.
- **AI-Driven Remediation**: Utilizes AI agents to perform the necessary code changes to remediate identified CVEs. The agents are designed to handle both in-house and third-party images, with a focus on accuracy and reliability.
- **Automated Pull Request (PR) Creation**: For each remediation, the framework automatically creates a new branch in the corresponding Git repository, applies the changes, and raises a PR. It ensures that the new branch is created from the latest version of the `main` branch to avoid conflicts.
- **Batch Processing**: Capable of processing multiple CVEs in a single run using a thread handler/manager to improve efficiency.
- **Slack Notifications**: Sends notifications to a designated Slack channel with the status of the remediation process, including a link to the generated PR.
- **Jenkins Integration**: Includes a `Jenkinsfile` to enable easy integration into a Jenkins-based CI/CD pipeline for full automation.

## High-Level Architecture

The framework is designed with a modular architecture to ensure scalability and maintainability. The key components include:

1.  **API Client**: Responsible for fetching the CVE scan reports.
2.  **Report Parser**: Parses the JSON-based scan reports and transforms them into a structured format.
3.  **Orchestrator**: The core component that manages the entire workflow, from fetching reports to sending notifications.
4.  **AI Agent (LLM Handler)**: Interacts with a large language model to generate code fixes for the identified CVEs.
5.  **Git Handler**: Manages all Git-related operations, including cloning repositories, creating branches, committing changes, and creating PRs.
6.  **Notification Service**: Sends alerts and updates to external services like Slack.
7.  **Thread Manager**: Manages the concurrent processing of multiple CVEs.

## Getting Started

### Prerequisites

- Python 3.8+
- Git
- Jenkins
- Access to a container image scanning tool API
- OpenAI API key (or other LLM provider)
- Slack webhook URL

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/cve-remediation-framework.git
    cd cve-remediation-framework
    ```

2.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure the environment variables:**

    Create a `.env` file in the root directory and add the following:

    ```
    SCAN_API_URL=https://your-scan-api.com/
    SCAN_API_TOKEN=your-api-token
    GIT_ACCESS_TOKEN=your-git-token
    LLM_API_KEY=your-llm-api-key
    SLACK_WEBHOOK_URL=your-slack-webhook-url
    ```

### Usage

The framework can be run from the command line or as a Jenkins job.

**Command Line:**

```bash
python -m src.main.orchestrator --product <product_name> --version <version>
```

**Jenkins:**

The included `Jenkinsfile` can be used to set up a pipeline in Jenkins. The pipeline will automatically trigger the remediation process based on the configured parameters.

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue if you have any suggestions or find any bugs.

## License

This project is licensed under the MIT License. See the `LICENSE` file for more details.
