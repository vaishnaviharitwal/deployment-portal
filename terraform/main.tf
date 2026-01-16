# Deployment Portal Terraform - Simplified

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

variable "aws_region" {
  default = "us-east-1"
}

variable "service_name" {
  type = string
}

variable "team_name" {
  type = string
}

# ECR Repository
resource "aws_ecr_repository" "service" {
  name                 = var.service_name
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {
    Team = var.team_name
  }
}

# IAM Role
resource "aws_iam_role" "service_role" {
  name = "${var.service_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
    }]
  })
}

# ECR Policy
resource "aws_iam_role_policy" "ecr_policy" {
  name   = "${var.service_name}-ecr-policy"
  role   = aws_iam_role.service_role.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage",
        "ecr:PutImage",
        "ecr:InitiateLayerUpload",
        "ecr:UploadLayerPart",
        "ecr:CompleteLayerUpload"
      ]
      Resource = aws_ecr_repository.service.arn
    }]
  })
}

output "ecr_repository_url" {
  value = aws_ecr_repository.service.repository_url
}

output "iam_role_arn" {
  value = aws_iam_role.service_role.arn
}
