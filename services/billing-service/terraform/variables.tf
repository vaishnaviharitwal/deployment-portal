variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "service_name" {
  description = "Name of the microservice"
  type        = string
  default     = "billing-service"
  
  validation {
    condition     = can(regex("^[a-z0-9\\-]{1,63}$", var.service_name))
    error_message = "Service name must be 1-63 characters, lowercase alphanumeric and hyphens only."
  }
}

variable "team_name" {
  description = "Team responsible for this service"
  type        = string
  default     = "billing"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
  
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "ecr_image_scan_on_push" {
  description = "Enable image scanning on push"
  type        = bool
  default     = true
}

variable "ecr_images_to_keep" {
  description = "Number of ECR images to keep"
  type        = number
  default     = 10
  
  validation {
    condition     = var.ecr_images_to_keep > 0 && var.ecr_images_to_keep <= 100
    error_message = "Must keep between 1 and 100 images."
  }
}

variable "tags" {
  description = "Additional tags for all resources"
  type        = map(string)
  default     = {}
}
