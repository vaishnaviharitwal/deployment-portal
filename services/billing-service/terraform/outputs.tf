output "ecr_repository_url" {
  description = "URL of the ECR repository"
  value       = aws_ecr_repository.billing-service.repository_url
}

output "ecr_repository_arn" {
  description = "ARN of the ECR repository"
  value       = aws_ecr_repository.billing-service.arn
}

output "iam_role_arn" {
  description = "ARN of the IAM role for the service"
  value       = aws_iam_role.billing-service_service_role.arn
}

output "iam_role_name" {
  description = "Name of the IAM role for the service"
  value       = aws_iam_role.billing-service_service_role.name
}

output "service_name" {
  description = "Service name"
  value       = var.service_name
}

output "region" {
  description = "AWS region where resources are created"
  value       = var.aws_region
}

output "account_id" {
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}

output "terraform_version" {
  description = "Terraform version used"
  value       = "~> 1.0"
}
