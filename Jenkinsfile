pipeline {
    agent any

    environment {
        SCAN_API_URL = credentials('scan-api-url')
        SCAN_API_TOKEN = credentials('scan-api-token')
        GIT_ACCESS_TOKEN = credentials('git-access-token')
        LLM_API_KEY = credentials('llm-api-key')
        SLACK_WEBHOOK_URL = credentials('slack-webhook-url')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                sh 'python -m unittest discover src/test'
            }
        }

        stage('Run CVE Remediation') {
            steps {
                sh 'python -m src.main.orchestrator --product "example-product" --version "1.0.0"'
            }
        }
    }

    post {
        always {
            echo 'Pipeline finished.'
        }
    }
}
