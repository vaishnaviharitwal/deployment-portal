# Terraform Kubernetes Module

variable "service_name" {
  type        = string
  description = "Name of the microservice"
}

variable "team_name" {
  type        = string
  description = "Team owning the service"
}

variable "iam_role_arn" {
  type        = string
  description = "IAM role ARN for IRSA"
}

resource "kubernetes_namespace" "service" {
  metadata {
    name = "${var.service_name}-ns"
    labels = {
      name = var.service_name
      team = var.team_name
    }
  }
}

resource "kubernetes_service_account" "service" {
  metadata {
    name      = var.service_name
    namespace = kubernetes_namespace.service.metadata[0].name
    annotations = {
      "eks.amazonaws.com/role-arn" = var.iam_role_arn
    }
  }
}

resource "kubernetes_resource_quota" "service" {
  metadata {
    name      = "${var.service_name}-quota"
    namespace = kubernetes_namespace.service.metadata[0].name
  }

  spec {
    hard = {
      "requests.cpu"    = "10"
      "requests.memory" = "20Gi"
      "limits.cpu"      = "20"
      "limits.memory"   = "40Gi"
      "pods"            = "50"
    }
  }
}

output "namespace_name" {
  value = kubernetes_namespace.service.metadata[0].name
}

output "service_account_name" {
  value = kubernetes_service_account.service.metadata[0].name
}
