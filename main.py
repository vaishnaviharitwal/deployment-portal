"""
Deployment Portal Backend - Simplified
Microservice registration and auto-provisioning
Feature 1: Register microservice
Feature 2: Trigger deployment job (simulation)
Feature 3: Health Dashboard with metrics
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uuid
import json
from typing import Optional, Dict, List
from pathlib import Path
from datetime import datetime, timedelta
import asyncio
import random

app = FastAPI(title="Deployment Portal")

# In-memory storage
services = {}
builds = {}  # Track build jobs
SERVICES_DIR = Path(__file__).parent / "services"
SERVICES_DIR.mkdir(parents=True, exist_ok=True)

class ServiceRequest(BaseModel):
    service_name: str = Field(..., min_length=1, max_length=63)
    team_name: str
    repo_url: str

class ServiceResponse(BaseModel):
    id: str
    service_name: str
    team_name: str
    repo_url: str
    ecr_uri: str
    iam_role_arn: str
    k8s_namespace: str
    jenkins_pipeline: str
    gitlab_ci: str
    k8s_manifest_path: str
    jenkins_file_path: str
    gitlab_ci_path: str
    terraform_main_path: str
    terraform_vars_path: str
    terraform_outputs_path: str

class DeploymentRequest(BaseModel):
    service_id: str

class BuildResponse(BaseModel):
    build_id: str
    service_id: str
    service_name: str
    status: str
    created_at: str
    updated_at: str
    message: str

class HealthMetrics(BaseModel):
    """Health metrics for a service"""
    service_id: str
    service_name: str
    service_team: str
    deployment_status: str  # SUCCESS, RUNNING, FAILED, PENDING
    last_deployment_time: str
    pod_count: int
    desired_replicas: int
    ready_replicas: int
    cpu_usage_percent: float
    memory_usage_percent: float
    memory_used_mb: float
    memory_limit_mb: float
    namespace: str
    last_update: str

class DashboardSummary(BaseModel):
    """Overall health dashboard summary"""
    total_services: int
    healthy_services: int
    unhealthy_services: int
    pending_deployments: int
    average_cpu_usage: float
    average_memory_usage: float
    services: List[HealthMetrics]

@app.post("/api/v1/services/register", response_model=ServiceResponse)
async def register_service(req: ServiceRequest):
    """Feature 1: Register a microservice and generate CI/CD files"""
    service_id = str(uuid.uuid4())[:8]
    
    # Create service directory with parents
    service_dir = SERVICES_DIR / req.service_name
    service_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate resources
    ecr_uri = f"123456789.dkr.ecr.us-east-1.amazonaws.com/{req.service_name}"
    iam_role_arn = f"arn:aws:iam::123456789:role/{req.service_name}-role"
    k8s_namespace = f"{req.service_name}-ns"
    
    jenkins_pipeline = generate_jenkins(req.service_name, req.repo_url)
    gitlab_ci = generate_gitlab(req.service_name)
    k8s_manifest = generate_k8s_manifest(req.service_name, ecr_uri)
    terraform_main, terraform_vars, terraform_outputs = generate_terraform(req.service_name, req.team_name)
    
    # Save files
    k8s_file = service_dir / "k8s-deployment.yaml"
    jenkins_file = service_dir / "Jenkinsfile"
    gitlab_file = service_dir / ".gitlab-ci.yml"
    terraform_dir = service_dir / "terraform"
    terraform_dir.mkdir(parents=True, exist_ok=True)
    terraform_main_file = terraform_dir / "main.tf"
    terraform_vars_file = terraform_dir / "variables.tf"
    terraform_outputs_file = terraform_dir / "outputs.tf"
    
    k8s_file.write_text(k8s_manifest)
    jenkins_file.write_text(jenkins_pipeline)
    gitlab_file.write_text(gitlab_ci)
    terraform_main_file.write_text(terraform_main)
    terraform_vars_file.write_text(terraform_vars)
    terraform_outputs_file.write_text(terraform_outputs)
    
    service = {
        "id": service_id,
        "service_name": req.service_name,
        "team_name": req.team_name,
        "repo_url": req.repo_url,
        "ecr_uri": ecr_uri,
        "iam_role_arn": iam_role_arn,
        "k8s_namespace": k8s_namespace,
        "jenkins_pipeline": jenkins_pipeline,
        "gitlab_ci": gitlab_ci,
        "k8s_manifest_path": str(k8s_file),
        "jenkins_file_path": str(jenkins_file),
        "gitlab_ci_path": str(gitlab_file),
        "terraform_main_path": str(terraform_main_file),
        "terraform_vars_path": str(terraform_vars_file),
        "terraform_outputs_path": str(terraform_outputs_file),
        # Feature 3: Health tracking
        "created_at": datetime.utcnow().isoformat(),
        "last_deployment_time": datetime.utcnow().isoformat(),
        "deployment_status": "SUCCESS",
        "pod_count": 2,
        "desired_replicas": 2,
        "terraform_status": "PENDING"
    }
    
    services[service_id] = service
    return service

@app.get("/api/v1/services/{service_id}", response_model=ServiceResponse)
async def get_service(service_id: str):
    """Get service details"""
    if service_id not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    return services[service_id]

@app.get("/api/v1/services")
async def list_services():
    """List all services"""
    return list(services.values())

@app.post("/api/v1/services/{service_id}/deploy", response_model=BuildResponse)
async def trigger_deployment(service_id: str):
    """Feature 2: Trigger a deployment job (simulation)"""
    if service_id not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service = services[service_id]
    build_id = f"build-{str(uuid.uuid4())[:8]}"
    now = datetime.utcnow().isoformat()
    
    # Create build record
    build = {
        "build_id": build_id,
        "service_id": service_id,
        "service_name": service["service_name"],
        "status": "QUEUED",
        "created_at": now,
        "updated_at": now,
        "message": f"Deployment job queued for {service['service_name']}"
    }
    
    builds[build_id] = build
    
    # Simulate status progression in background
    asyncio.create_task(simulate_build_progression(build_id))
    
    return build

@app.get("/api/v1/builds/{build_id}", response_model=BuildResponse)
async def get_build_status(build_id: str):
    """Get build/deployment job status"""
    if build_id not in builds:
        raise HTTPException(status_code=404, detail="Build not found")
    return builds[build_id]

@app.get("/api/v1/services/{service_id}/builds")
async def list_service_builds(service_id: str):
    """List all builds for a service"""
    if service_id not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service_builds = [b for b in builds.values() if b["service_id"] == service_id]
    return service_builds

@app.get("/api/v1/health/dashboard", response_model=DashboardSummary)
async def get_health_dashboard():
    """Feature 3: Get overall health dashboard with metrics for all services"""
    health_metrics_list = []
    healthy_count = 0
    pending_count = 0
    total_cpu = 0
    total_memory = 0
    
    for service_id, service in services.items():
        metrics = generate_health_metrics(service_id, service)
        health_metrics_list.append(metrics)
        
        if metrics.deployment_status == "SUCCESS":
            healthy_count += 1
        elif metrics.deployment_status == "PENDING":
            pending_count += 1
        
        total_cpu += metrics.cpu_usage_percent
        total_memory += metrics.memory_usage_percent
    
    total_services = len(services)
    avg_cpu = (total_cpu / total_services) if total_services > 0 else 0
    avg_memory = (total_memory / total_services) if total_services > 0 else 0
    
    return {
        "total_services": total_services,
        "healthy_services": healthy_count,
        "unhealthy_services": total_services - healthy_count,
        "pending_deployments": pending_count,
        "average_cpu_usage": round(avg_cpu, 2),
        "average_memory_usage": round(avg_memory, 2),
        "services": health_metrics_list
    }

@app.get("/api/v1/health/services/{service_id}", response_model=HealthMetrics)
async def get_service_health(service_id: str):
    """Feature 3: Get detailed health metrics for a specific service"""
    if service_id not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service = services[service_id]
    return generate_health_metrics(service_id, service)

@app.post("/api/v1/services/{service_id}/provision-infra")
async def provision_infrastructure(service_id: str):
    """Trigger Terraform to provision AWS infrastructure"""
    if service_id not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service = services[service_id]
    terraform_dir = Path(service["terraform_main_path"]).parent
    
    # Simulate terraform init and apply
    return {
        "service_id": service_id,
        "service_name": service["service_name"],
        "terraform_status": "PROVISIONING",
        "message": f"Provisioning infrastructure for {service['service_name']}...",
        "terraform_dir": str(terraform_dir),
        "ecr_uri": service["ecr_uri"],
        "iam_role_arn": service["iam_role_arn"],
        "resources_created": [
            {"type": "aws_ecr_repository", "id": service["ecr_uri"].split("/")[-1]},
            {"type": "aws_iam_role", "id": service["service_name"] + "-role"},
            {"type": "aws_iam_role_policy", "id": service["service_name"] + "-policy"}
        ],
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}
async def simulate_build_progression(build_id: str):
    """Simulate build progression through statuses"""
    await asyncio.sleep(2)
    builds[build_id]["status"] = "RUNNING"
    builds[build_id]["updated_at"] = datetime.utcnow().isoformat()
    builds[build_id]["message"] = "Building and pushing Docker image..."
    
    # Update service deployment status
    for service_id, service in services.items():
        for build in builds.values():
            if build["build_id"] == build_id and build["service_id"] == service_id:
                service["deployment_status"] = "RUNNING"
    
    await asyncio.sleep(3)
    # Randomly succeed or fail (90% success rate)
    success = random.random() < 0.9
    if success:
        builds[build_id]["status"] = "SUCCESS"
        builds[build_id]["message"] = "Deployment completed successfully"
        # Update service
        for service_id, service in services.items():
            if service_id in [b["service_id"] for b in builds.values() if b["build_id"] == build_id]:
                service["deployment_status"] = "SUCCESS"
                service["last_deployment_time"] = datetime.utcnow().isoformat()
    else:
        builds[build_id]["status"] = "FAILED"
        builds[build_id]["message"] = "Deployment failed - check logs"
        # Update service
        for service_id, service in services.items():
            if service_id in [b["service_id"] for b in builds.values() if b["build_id"] == build_id]:
                service["deployment_status"] = "FAILED"
    
    builds[build_id]["updated_at"] = datetime.utcnow().isoformat()

def generate_health_metrics(service_id: str, service: dict) -> HealthMetrics:
    """Generate health metrics for a service with realistic simulated values"""
    # Base metrics from service
    service_name = service.get("service_name", "unknown")
    team_name = service.get("team_name", "unknown")
    deployment_status = service.get("deployment_status", "PENDING")
    last_deployment = service.get("last_deployment_time", datetime.utcnow().isoformat())
    pod_count = service.get("pod_count", 2)
    desired_replicas = service.get("desired_replicas", 2)
    
    # Simulate realistic pod readiness based on deployment status
    if deployment_status == "SUCCESS":
        ready_replicas = desired_replicas
    elif deployment_status == "RUNNING":
        ready_replicas = max(0, desired_replicas - 1)
    else:
        ready_replicas = 0
    
    # Generate realistic CPU/Memory usage with some variance
    base_cpu = random.uniform(15, 45)
    base_memory = random.uniform(30, 70)
    
    # Adjust based on pod count
    cpu_usage = min(90, base_cpu * (pod_count / 2))
    memory_usage = min(90, base_memory * (pod_count / 2))
    
    memory_limit = 512  # MB per pod
    memory_used = (memory_usage / 100) * memory_limit * pod_count
    
    return HealthMetrics(
        service_id=service_id,
        service_name=service_name,
        service_team=team_name,
        deployment_status=deployment_status,
        last_deployment_time=last_deployment,
        pod_count=pod_count,
        desired_replicas=desired_replicas,
        ready_replicas=ready_replicas,
        cpu_usage_percent=round(cpu_usage, 2),
        memory_usage_percent=round(memory_usage, 2),
        memory_used_mb=round(memory_used, 2),
        memory_limit_mb=memory_limit * pod_count,
        namespace=service.get("k8s_namespace", "default"),
        last_update=datetime.utcnow().isoformat()
    )


def generate_k8s_manifest(service_name: str, ecr_uri: str) -> str:
    """Generate Kubernetes deployment manifest"""
    return f"""apiVersion: v1
kind: Namespace
metadata:
  name: {service_name}-ns

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {service_name}
  namespace: {service_name}-ns
spec:
  replicas: 2
  selector:
    matchLabels:
      app: {service_name}
  template:
    metadata:
      labels:
        app: {service_name}
    spec:
      containers:
      - name: {service_name}
        image: {ecr_uri}:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "256Mi"
            cpu: "500m"

---
apiVersion: v1
kind: Service
metadata:
  name: {service_name}
  namespace: {service_name}-ns
spec:
  selector:
    app: {service_name}
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
"""

def generate_jenkins(service_name: str, repo_url: str) -> str:
    """Generate Jenkinsfile"""
    return f"""pipeline {{
    agent any
    
    environment {{
        SERVICE_NAME = '{service_name}'
        ECR_REPO = '123456789.dkr.ecr.us-east-1.amazonaws.com/{service_name}'
        AWS_REGION = 'us-east-1'
    }}
    
    stages {{
        stage('Checkout') {{
            steps {{
                git '{repo_url}'
            }}
        }}
        
        stage('Test') {{
            steps {{
                sh 'echo "Running tests for {service_name}..."'
            }}
        }}
        
        stage('Build & Push') {{
            steps {{
                sh '''
                    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO
                    docker build -t $ECR_REPO:latest .
                    docker push $ECR_REPO:latest
                '''
            }}
        }}
        
        stage('Deploy') {{
            steps {{
                sh '''
                    kubectl set image deployment/{service_name} {service_name}=$ECR_REPO:latest -n {service_name}-ns
                    kubectl rollout status deployment/{service_name} -n {service_name}-ns
                '''
            }}
        }}
    }}
    
    post {{
        always {{
            echo "Pipeline completed for {service_name}"
        }}
        success {{
            echo "Successfully deployed {service_name}"
        }}
        failure {{
            echo "Failed to deploy {service_name}"
        }}
    }}
}}"""

def generate_gitlab(service_name: str) -> str:
    """Generate .gitlab-ci.yml"""
    return f"""stages:
  - test
  - build
  - deploy

variables:
  ECR_REPO: "123456789.dkr.ecr.us-east-1.amazonaws.com/{service_name}"
  AWS_REGION: "us-east-1"
  K8S_NAMESPACE: "{service_name}-ns"

test:
  stage: test
  image: python:3.11
  script:
    - echo "Running tests for {service_name}..."
    - echo "Test stage completed"

build:
  stage: build
  image: docker:latest
  services:
    - docker:dind
  before_script:
    - apk add --no-cache aws-cli
  script:
    - aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO
    - docker build -t $ECR_REPO:latest .
    - docker push $ECR_REPO:latest
  only:
    - main

deploy:
  stage: deploy
  image: bitnami/kubectl:latest
  before_script:
    - mkdir -p $HOME/.kube
    - echo $KUBE_CONFIG | base64 -d > $HOME/.kube/config
  script:
    - kubectl set image deployment/{service_name} {service_name}=$ECR_REPO:latest -n $K8S_NAMESPACE
    - kubectl rollout status deployment/{service_name} -n $K8S_NAMESPACE
  only:
    - main
"""

def generate_terraform(service_name: str, team_name: str) -> tuple:
    """Generate Terraform configuration files for AWS infrastructure"""
    
    # main.tf - Resource definitions
    main_tf = f"""# Terraform configuration for {service_name} microservice
# Auto-generated by Deployment Portal

terraform {{
  required_version = ">= 1.0"
  required_providers {{
    aws = {{
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }}
  }}
}}

provider "aws" {{
  region = var.aws_region
  
  default_tags {{
    tags = {{
      Service     = var.service_name
      Team        = var.team_name
      Environment = var.environment
      ManagedBy   = "Terraform"
      CreatedAt   = "2026-01-16"
    }}
  }}
}}

# ECR Repository for Docker images
resource "aws_ecr_repository" "{service_name}" {{
  name                 = var.service_name
  image_tag_mutability = "MUTABLE"
  
  image_scanning_configuration {{
    scan_on_push = true
  }}
  
  tags = {{
    Name = "${{var.service_name}}-ecr"
  }}
}}

# ECR Lifecycle policy - keep only 10 most recent images
resource "aws_ecr_lifecycle_policy" "{service_name}" {{
  repository = aws_ecr_repository.{service_name}.name

  policy = jsonencode({{
    rules = [
      {{
        rulePriority = 1
        description  = "Keep only 10 most recent images"
        selection = {{
          tagStatus       = "any"
          countType       = "imageCountMoreThan"
          countNumber     = 10
        }}
        action = {{
          type = "expire"
        }}
      }}
    ]
  }})
}}

# IAM Role for the microservice (for pod permissions)
resource "aws_iam_role" "{service_name}_service_role" {{
  name = "${{var.service_name}}-service-role"
  
  assume_role_policy = jsonencode({{
    Version = "2012-10-17"
    Statement = [
      {{
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {{
          Service = "ec2.amazonaws.com"
        }}
      }},
      {{
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {{
          AWS = "arn:aws:iam::${{data.aws_caller_identity.current.account_id}}:role/EKSNodeRole"
        }}
      }}
    ]
  }})
}}

# IAM Policy - ECR access (least privilege)
resource "aws_iam_role_policy" "{service_name}_ecr_policy" {{
  name = "${{var.service_name}}-ecr-policy"
  role = aws_iam_role.{service_name}_service_role.id

  policy = jsonencode({{
    Version = "2012-10-17"
    Statement = [
      {{
        Sid    = "ECRPullAccess"
        Effect = "Allow"
        Action = [
          "ecr:GetAuthorizationToken",
          "ecr:BatchGetImage",
          "ecr:GetDownloadUrlForLayer",
          "ecr:DescribeImages"
        ]
        Resource = [
          aws_ecr_repository.{service_name}.arn
        ]
      }},
      {{
        Sid    = "CloudWatchLogs"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${{var.aws_region}}:${{data.aws_caller_identity.current.account_id}}:log-group:/aws/eks/{service_name}:*"
      }}
    ]
  }})
}}

# Data source to get current AWS account ID
data "aws_caller_identity" "current" {{}}
"""

    # variables.tf - Input variables
    variables_tf = f"""variable "aws_region" {{
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}}

variable "service_name" {{
  description = "Name of the microservice"
  type        = string
  default     = "{service_name}"
  
  validation {{
    condition     = can(regex("^[a-z0-9\\\\-]{{1,63}}$", var.service_name))
    error_message = "Service name must be 1-63 characters, lowercase alphanumeric and hyphens only."
  }}
}}

variable "team_name" {{
  description = "Team responsible for this service"
  type        = string
  default     = "{team_name}"
}}

variable "environment" {{
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
  
  validation {{
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }}
}}

variable "ecr_image_scan_on_push" {{
  description = "Enable image scanning on push"
  type        = bool
  default     = true
}}

variable "ecr_images_to_keep" {{
  description = "Number of ECR images to keep"
  type        = number
  default     = 10
  
  validation {{
    condition     = var.ecr_images_to_keep > 0 && var.ecr_images_to_keep <= 100
    error_message = "Must keep between 1 and 100 images."
  }}
}}

variable "tags" {{
  description = "Additional tags for all resources"
  type        = map(string)
  default     = {{}}
}}
"""

    # outputs.tf - Output values
    outputs_tf = f"""output "ecr_repository_url" {{
  description = "URL of the ECR repository"
  value       = aws_ecr_repository.{service_name}.repository_url
}}

output "ecr_repository_arn" {{
  description = "ARN of the ECR repository"
  value       = aws_ecr_repository.{service_name}.arn
}}

output "iam_role_arn" {{
  description = "ARN of the IAM role for the service"
  value       = aws_iam_role.{service_name}_service_role.arn
}}

output "iam_role_name" {{
  description = "Name of the IAM role for the service"
  value       = aws_iam_role.{service_name}_service_role.name
}}

output "service_name" {{
  description = "Service name"
  value       = var.service_name
}}

output "region" {{
  description = "AWS region where resources are created"
  value       = var.aws_region
}}

output "account_id" {{
  description = "AWS Account ID"
  value       = data.aws_caller_identity.current.account_id
}}

output "terraform_version" {{
  description = "Terraform version used"
  value       = "~> 1.0"
}}
"""
    
    return main_tf, variables_tf, outputs_tf


