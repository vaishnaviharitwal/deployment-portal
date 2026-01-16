# Terraform ECR Module

variable "service_name" {
  type        = string
  description = "Name of the microservice"
}

variable "team_name" {
  type        = string
  description = "Name of the team owning the service"
}

variable "aws_region" {
  type        = string
  description = "AWS region"
}

variable "environment" {
  type        = string
  default     = "production"
  description = "Environment name"
}

resource "aws_ecr_repository" "service" {
  name                 = var.service_name
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {
    Name        = var.service_name
    Team        = var.team_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

resource "aws_ecr_lifecycle_policy" "service" {
  repository = aws_ecr_repository.service.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep last 30 images"
        selection = {
          tagStatus     = "any"
          countType     = "imageCountMoreThan"
          countNumber   = 30
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

output "repository_url" {
  value       = aws_ecr_repository.service.repository_url
  description = "ECR repository URL"
}

output "repository_arn" {
  value       = aws_ecr_repository.service.arn
  description = "ECR repository ARN"
}
