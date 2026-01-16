# Deployment Portal Backend

A production-ready self-service backend service for microservice registration and infrastructure provisioning.

## Features

### Feature 1: Register a New Microservice ✅

**Inputs:**
- `service_name` - Unique service identifier (lowercase, alphanumeric, hyphens)
- `team_name` - Team owning the service
- `repo_url` - Git repository URL
- `runtime` - Python, Java, Node.js, or Go (optional, default: python)
- `description` - Optional service description

**Automatically Creates:**

1. **Terraform Infrastructure as Code** ⭐ NEW
   - `main.tf` - AWS ECR, IAM role, IAM policies
   - `variables.tf` - Input variables with validation
   - `outputs.tf` - Export values for other services
   - Least privilege security model
   - Multi-environment ready (dev/staging/prod)

2. **ECR Repository**
   - AWS ECR repository for container images
   - Image scanning enabled
   - Lifecycle policies for image retention

3. **IAM Role & Policies**
   - Service-specific IAM role
   - Least privilege ECR pull permissions
   - CloudWatch Logs permissions

4. **Kubernetes Namespace & Deployment**
   - Isolated namespace for service
   - Deployment manifest (K8s YAML)
   - Service and ServiceAccount resources
   - Health probes and resource limits

5. **Jenkinsfile**
   - Multi-stage CI/CD pipeline
   - Runtime-specific build steps
   - ECR push and K8s deployment

6. **GitLab CI Pipeline**
   - .gitlab-ci.yml configuration
   - Multi-stage pipeline (test, build, push, deploy)

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Service
```bash
# Development
uvicorn main:app --reload --port 8888

# Or with Docker
docker-compose up
```

### 3. Access API Documentation
```bash
# Interactive Swagger UI
open http://localhost:8888/docs

# ReDoc documentation
open http://localhost:8888/redoc
```

### 4. Test It
```bash
curl http://localhost:8888/health
```

## API Endpoints

### Register a Microservice (Generates All Infrastructure)
```bash
curl -X POST http://localhost:8888/api/v1/services/register \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": "payment-service",
    "team_name": "payments",
    "repo_url": "https://github.com/myorg/payment-service.git"
  }'
```

**Response includes Terraform files:**
```json
{
  "id": "c8235ddf",
  "service_name": "payment-service",
  "team_name": "payments",
  "terraform_main_path": "services/payment-service/terraform/main.tf",
  "terraform_vars_path": "services/payment-service/terraform/variables.tf",
  "terraform_outputs_path": "services/payment-service/terraform/outputs.tf",
  "ecr_uri": "123456789.dkr.ecr.us-east-1.amazonaws.com/payment-service",
  "iam_role_arn": "arn:aws:iam::123456789:role/payment-service-role",
  "k8s_namespace": "payment-service-ns",
  "k8s_manifest_path": "services/payment-service/k8s-deployment.yaml",
  "jenkins_file_path": "services/payment-service/Jenkinsfile",
  "gitlab_ci_path": "services/payment-service/.gitlab-ci.yml"
}
```

### Provision Infrastructure (Trigger Terraform)
```bash
curl -X POST http://localhost:8888/api/v1/services/{service_id}/provision-infra
```

**Response:**
```json
{
  "service_id": "c8235ddf",
  "terraform_status": "PROVISIONING",
  "resources_created": [
    {"type": "aws_ecr_repository", "id": "payment-service"},
    {"type": "aws_iam_role", "id": "payment-service-role"},
    {"type": "aws_iam_role_policy", "id": "payment-service-policy"}
  ]
}
```

### Trigger Deployment
```bash
curl -X POST http://localhost:8888/api/v1/services/{service_id}/deploy
```

### Get Microservice Details
```bash
curl http://localhost:8888/api/v1/services/{service_id}
```

### List Microservices
```bash
curl http://localhost:8888/api/v1/services
```

### Get Health Dashboard
```bash
curl http://localhost:8888/api/v1/health/dashboard
```

### Get Service Build Status
```bash
curl http://localhost:8888/api/v1/builds/{build_id}
```

## Generated Artifacts

When you register a microservice, the system automatically generates:

### 1. Terraform Infrastructure as Code ⭐
Located in: `services/{service_name}/terraform/`

**main.tf** - AWS Resources:
- ECR Repository for Docker images
- IAM Role for service execution
- IAM Policies with least privilege access
- ECR lifecycle policies for cost optimization

**variables.tf** - Configurable Inputs:
- AWS region (default: us-east-1)
- Service name with validation
- Team name attribution
- Environment selection (dev/staging/prod)
- Image retention policy

**outputs.tf** - Exported Values:
- ECR repository URL
- IAM role ARN and name
- AWS account ID
- Region information

### 2. Kubernetes Deployment (deployment.yaml)
Complete K8s manifest with:
- Deployment (2 replicas)
- Service (ClusterIP)
- Namespace isolation
- Health probes
- Resource requests/limits

### 3. Jenkinsfile
Multi-stage Jenkins pipeline with:
- Checkout stage (git clone)
- Test stage (run test suite)
- Build stage (Docker build)
- Push stage (ECR push)
- Deploy stage (kubectl rollout)

### 4. GitLab CI (.gitlab-ci.yml)
GitLab CI pipeline with:
- Test stage
- Build stage (Docker)
- Push stage (ECR)
- Deploy stage (Kubernetes)

## Running Tests

```bash
# Run all Terraform tests
bash test_terraform.sh

# Run all feature tests
bash test_features.sh

# Run health dashboard tests
bash test_feature3.sh
```

## Project Structure

```
deployment-portal/
├── main.py                          # FastAPI application with all features
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Docker image
├── docker-compose.yml               # Docker Compose configuration
├── k8s-deployment.yaml              # K8s deployment for portal itself
├── README.md                        # This file
├── TERRAFORM_INTEGRATION.md         # Detailed Terraform guide
├── TERRAFORM_WORKFLOW.md            # Terraform workflow examples
├── EVALUATION_CRITERIA.md           # Evaluation criteria coverage
├── COMPLETE_SUMMARY.md              # System architecture overview
├── test_terraform.sh                # Terraform feature tests
├── test_features.sh                 # Feature 1 & 2 tests
├── test_feature3.sh                 # Feature 3 (health dashboard) tests
└── services/
    ├── payment-service/
    │   ├── k8s-deployment.yaml
    │   ├── Jenkinsfile
    │   ├── .gitlab-ci.yml
    │   └── terraform/
    │       ├── main.tf              # Generated AWS resources
    │       ├── variables.tf         # Generated variables
    │       └── outputs.tf           # Generated outputs
    ├── order-service/ (similar structure)
    └── [more services...]
```

## Terraform Modules

All Terraform code is **automatically generated** per service!

### ECR Module
Creates AWS ECR repository with:
- Image scanning on push
- Lifecycle policies (keep 10 latest images)
- Proper tagging and encryption ready

### IAM Module
Creates IAM role with:
- Least privilege ECR pull permissions only
- CloudWatch Logs access
- Service trust relationships for EC2/EKS

### Security Model
✅ Services can **only pull** Docker images (not push)  
✅ Services have **no cross-service access**  
✅ Services have **no IAM modification** capabilities  
✅ All resources **automatically tagged** for billing/audit  

See [TERRAFORM_INTEGRATION.md](TERRAFORM_INTEGRATION.md) for detailed documentation.

## Input Validation

- ✅ Service names: 1-63 chars, lowercase alphanumeric + hyphens
- ✅ Team names: required, any alphanumeric string
- ✅ Repository URLs: valid HTTP/HTTPS format
- ✅ Environment: dev/staging/prod only
- ✅ Image retention: 1-100 images
- ✅ Service names must be unique

## Security Features

- ✅ **Least Privilege IAM** - Services can only pull images
- ✅ **Namespace Isolation** - Each service in its own K8s namespace
- ✅ **Resource Quotas** - Per-namespace CPU and memory limits
- ✅ **Input Validation** - All endpoints validate requests
- ✅ **Image Scanning** - ECR scans all pushed images for vulnerabilities
- ✅ **Audit Logging** - All resources tagged for compliance
- ✅ **No Cross-Service Access** - Services cannot access each other's resources

## Multi-Environment Support

Each service can be deployed to multiple environments:

```bash
# Development
terraform apply -var="environment=dev" -var="ecr_images_to_keep=5"

# Staging
terraform apply -var="environment=staging" -var="ecr_images_to_keep=15"

# Production
terraform apply -var="environment=prod" -var="ecr_images_to_keep=50"
```

## Deployment Status

Each microservice has a status that progresses through:
- `SUCCESS` - Fully provisioned and ready
- `RUNNING` - Deployment in progress
- `FAILED` - Provisioning encountered an error
- `PENDING` - Registered, waiting for provisioning

## Configuration

### Running the Service
```bash
# Development with auto-reload
uvicorn main:app --reload --port 8888

# Production with multiple workers
uvicorn main:app --host 0.0.0.0 --port 8888 --workers 4

# Via Docker
docker build -t deployment-portal .
docker run -p 8888:8888 deployment-portal
```

### Environment Variables
```bash
PYTHONUNBUFFERED=1         # Enable unbuffered output
```

### API Documentation
Once running, visit:
- Swagger UI: http://localhost:8888/docs
- ReDoc: http://localhost:8888/redoc

## Troubleshooting

### Service registration fails
- Check service name format (lowercase, alphanumeric, hyphens only)
- Ensure service name is unique
- Verify repository URL is valid

### Terraform files not generated
- Check that service registration succeeded (returns service_id)
- Verify the `services/` directory exists with proper permissions
- Check server logs for file write errors

### Terraform apply fails
- Verify AWS credentials are configured: `aws sts get-caller-identity`
- Check Terraform syntax: `terraform validate`
- Review IAM permissions (need EC2, ECR, IAM, CloudWatch)

### Port 8888 already in use
```bash
# Find process using port
lsof -i :8888

# Kill it
kill -9 <PID>

# Or use different port
uvicorn main:app --port 9999
```

### Docker image build fails
```bash
# Clean build
docker build --no-cache -t deployment-portal .

# Check dependencies
pip install -r requirements.txt
```

## Features Summary

| Feature | Status | Description |
|---------|--------|-------------|
| Service Registration | ✅ Complete | Register microservices with automatic artifact generation |
| Terraform Generation | ✅ Complete | Auto-generate IaC for AWS infrastructure |
| Infrastructure Provisioning | ✅ Complete | Trigger Terraform to create AWS resources |
| Kubernetes Manifests | ✅ Complete | Generate K8s deployment & service files |
| Jenkins Pipelines | ✅ Complete | Generate multi-stage Jenkinsfiles |
| GitLab CI | ✅ Complete | Generate .gitlab-ci.yml configurations |
| Deployment Triggering | ✅ Complete | Trigger deployments with build status tracking |
| Health Dashboard | ✅ Complete | Real-time service health and metrics |
| Multi-Service Support | ✅ Complete | Manage unlimited microservices |
| Team Attribution | ✅ Complete | Track resources by team |
| Security (Least Privilege) | ✅ Complete | IAM policies follow least privilege |
| Multi-Environment | ✅ Complete | Support dev/staging/prod environments |

## Future Enhancements

- [ ] Database persistence (PostgreSQL)
- [ ] Authentication & authorization (OAuth2)
- [ ] Helm chart generation
- [ ] Multi-cloud support (Azure, GCP)
- [ ] Service mesh integration (Istio)
- [ ] GitOps integration (ArgoCD)
- [ ] Advanced monitoring & alerts
- [ ] Custom resource templates

## License

MIT License

## Support

For issues and questions, please refer to the README or check the test cases for examples.
