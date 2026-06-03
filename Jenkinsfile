pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'fraud-detection-api:v1'
        NAMESPACE    = 'fraud-detection-prod'
    }

    stages {
        stage('1. Environment Setup') {
            steps {
                echo 'Checking workspace and active Python virtual environment...'
                // Python dependencies architecture mapping verification
                bat 'pip install -r src/requirements.txt'
            }
        }

        stage('2. Model Training & Tracking') {
            steps {
                echo 'Executing Real-Time Data Pipeline & MLflow Artifact Tracking...'
                bat 'python src/train.py'
            }
        }

        stage('3. Docker Image Build') {
            steps {
                echo 'Building containerized production image layers...'
                bat "docker build -t ${env.DOCKER_IMAGE} ."
            }
        }

        stage('4. Infrastructure Orchestration') {
            steps {
                echo 'Executing Terraform IaC definitions...'
                dir('terraform') {
                    bat 'terraform init'
                    bat 'terraform apply -auto-approve'
                }
            }
        }

        stage('5. Kubernetes Deploy') {
            steps {
                echo 'Loading container image and launching manifest controllers...'
                bat "minikube image load ${env.DOCKER_IMAGE}"
                bat 'kubectl apply -f kubernetes/deployment.yaml'
                bat 'kubectl apply -f kubernetes/service.yaml'
            }
        }
    }

    post {
        success {
            echo '🔥 MLOps End-to-End Pipeline Executed Successfully!'
        }
        failure {
            echo '❌ Pipeline failed. Checking structural logs for build recovery.'
        }
    }
}