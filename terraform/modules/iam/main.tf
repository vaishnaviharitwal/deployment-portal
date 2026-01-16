# Terraform IAM Module

variable "service_name" {
  type        = string
  description = "Name of the microservice"
}

variable "team_name" {
  type        = string
  description = "Name of the team"
}

variable "ecr_repository_arn" {
  type        = string
  description = "ECR repository ARN"
}

resource "aws_iam_role" "service" {
  name = "${var.service_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = [
            "ec2.amazonaws.com",
            "ecs-tasks.amazonaws.com",
            "eks.amazonaws.com"
          ]
        }
      }
    ]
  })

  tags = {
    Name      = var.service_name
    Team      = var.team_name
    ManagedBy = "Terraform"
  }
}

resource "aws_iam_role_policy" "ecr_policy" {
  name   = "${var.service_name}-ecr-policy"
  role   = aws_iam_role.service.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage",
          "ecr:PutImage",
          "ecr:InitiateLayerUpload",
          "ecr:UploadLayerPart",
          "ecr:CompleteLayerUpload",
          "ecr:GetAuthorizationToken"
        ]
        Resource = var.ecr_repository_arn
      }
    ]
  })
}

resource "aws_iam_role_policy" "logs_policy" {
  name   = "${var.service_name}-logs-policy"
  role   = aws_iam_role.service.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:log-group:/microservices/${var.service_name}/*"
      }
    ]
  })
}

output "role_arn" {
  value       = aws_iam_role.service.arn
  description = "IAM role ARN"
}

output "role_name" {
  value       = aws_iam_role.service.name
  description = "IAM role name"
}
