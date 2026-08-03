# ECS Fargate deployment

This project deploys two Fargate services from the same image:

- `documind-api`: FastAPI, reachable through an Application Load Balancer.
- `documind-worker`: Celery worker, with no public endpoint.

## AWS resources to create

Create these resources in `ap-south-1`, preferably in a VPC spanning at least two Availability Zones:

1. An ECR repository named `documind-api`.
2. An S3 bucket for uploads. Block public access and enable encryption.
3. RDS PostgreSQL with the `pgvector` extension enabled. Its private endpoint becomes the host in `DATABASE_URL`.
4. ElastiCache for Redis. Its private endpoint becomes the host in `REDIS_URL`, `CELERY_BROKER_URL`, and `CELERY_RESULT_BACKEND`.
5. A Secrets Manager secret for each runtime value: `DATABASE_URL`, `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`, and `OPENAI_API_KEY`.
6. An ECS cluster, CloudWatch log group, API service behind an Application Load Balancer, and a worker service without a load balancer.

Keep RDS and Redis private. Allow inbound PostgreSQL (5432) and Redis (6379) only from the ECS task security group. Allow inbound HTTP/HTTPS to the load balancer only.

## IAM

Create an ECS task role using `task-role-policy.json`, replacing `{{S3_BUCKET_NAME}}`. Create an ECS execution role with the standard `AmazonECSTaskExecutionRolePolicy` plus permission to read the five Secrets Manager values. Place the secret ARNs and role ARNs into the task-definition files before registering them.

The GitHub deploy role must be assumed with GitHub Actions OIDC. It needs permission to push to the ECR repository and update the two ECS services. Store its ARN as the `AWS_DEPLOY_ROLE_ARN` GitHub environment secret. Configure these production environment variables:

- `ECS_CLUSTER`
- `ECS_API_SERVICE`
- `ECS_WORKER_SERVICE`

## First deployment

1. Replace every `{{...}}` placeholder in both task-definition files with the real AWS values. Set `{{IMAGE_URI}}` to the ECR image ending in `:latest`; do not commit secret values.
2. Register both task definitions and create the ECS services.
3. Run `alembic upgrade head` once as a one-off ECS task using the API task definition and the command override `alembic upgrade head`.
4. Run the **Deploy to ECS** GitHub workflow. It builds and pushes the image, updates the `latest` tag, then restarts both services using the registered task definitions.
5. Check the load-balancer `/health` endpoint and CloudWatch logs for both services.

The workflow intentionally does not register task definitions: that prevents placeholder values or accidental infrastructure settings from being deployed automatically.
