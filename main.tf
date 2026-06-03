# 1. Terraform ko batana ke hum Kubernetes provider use kar rahe hain
terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23.0"
    }
  }
}

# 2. Minikube ke local context ke sath provider ko connect karna
provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "minikube"
}

# 3. Ek customized namespace create karna hamare project ke liye
resource "kubernetes_namespace" "fraud_namespace" {
  metadata {
    name = "fraud-detection-prod"
    labels = {
      environment = "production"
      managed_by  = "terraform"
    }
  }
}

# 4. Output check karne ke liye variable declaration
output "namespace_name" {
  value       = kubernetes_namespace.fraud_namespace.metadata[0].name
  description = "The name of the production namespace created by Terraform."
}