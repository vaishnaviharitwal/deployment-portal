# Terraform Live Configuration

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
  }

  backend "s3" {
    bucket         = "deployment-portal-tfstate"
    key            = "services/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}

provider "aws" {
  region = var.aws_region
}

variable "service_name" {
  type = string
}

variable "team_name" {
  type = string
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type    = string
  default = "production"
}

module "ecr" {
  source = "../modules/ecr"

  service_name = var.service_name
  team_name    = var.team_name
  aws_region   = var.aws_region
  environment  = var.environment
}

module "iam" {
  source = "../modules/iam"

  service_name        = var.service_name
  team_name           = var.team_name
  ecr_repository_arn  = module.ecr.repository_arn
}

output "ecr_repository_url" {
  value = module.ecr.repository_url
}

output "iam_role_arn" {
  value = module.iam.role_arn
}
