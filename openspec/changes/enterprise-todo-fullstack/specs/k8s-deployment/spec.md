## ADDED Requirements

### Requirement: API Deployment and Service

The system SHALL provide Kubernetes Deployment and Service manifests for the FastAPI backend.

#### Scenario: API Deployment configuration

- **WHEN** the API Deployment manifest is applied
- **THEN** it SHALL create 3 replicas of the API pod, with resource requests (cpu: 100m, memory: 128Mi) and limits (cpu:
  500m, memory: 512Mi), liveness probe on `/api/v1/health/live`, readiness probe on `/api/v1/health/ready`, and
  environment variables from ConfigMap and Secret

#### Scenario: API Service configuration

- **WHEN** the API Service manifest is applied
- **THEN** it SHALL create a ClusterIP service exposing port 8000 targeting the API pods

### Requirement: Web Deployment and Service

The system SHALL provide Kubernetes Deployment and Service manifests for the Next.js frontend.

#### Scenario: Web Deployment configuration

- **WHEN** the Web Deployment manifest is applied
- **THEN** it SHALL create 2 replicas with resource requests/limits and health probes

#### Scenario: Web Service configuration

- **WHEN** the Web Service manifest is applied
- **THEN** it SHALL create a ClusterIP service exposing port 3000

### Requirement: PostgreSQL StatefulSet

The system SHALL provide a StatefulSet manifest for PostgreSQL with persistent storage.

#### Scenario: PostgreSQL StatefulSet with PVC

- **WHEN** the PostgreSQL StatefulSet is applied
- **THEN** it SHALL create a single-replica StatefulSet with a PersistentVolumeClaim (1Gi), expose port 5432, and use
  credentials from a Secret

### Requirement: Redis Deployment

The system SHALL provide a Deployment manifest for Redis.

#### Scenario: Redis Deployment

- **WHEN** the Redis Deployment is applied
- **THEN** it SHALL create a single-replica Redis deployment with memory limit of 256Mi and expose port 6379

### Requirement: Ingress configuration

The system SHALL provide an Ingress manifest using Nginx Ingress Controller for routing external traffic.

#### Scenario: Path-based routing

- **WHEN** the Ingress manifest is applied
- **THEN** it SHALL route `/api/*` to the API service and `/*` to the Web service

### Requirement: HPA auto-scaling

The system SHALL provide a HorizontalPodAutoscaler for the API deployment.

#### Scenario: Scale up on high CPU

- **WHEN** API pod CPU utilization exceeds 70%
- **THEN** HPA SHALL scale up to a maximum of 10 replicas

#### Scenario: Scale down on low CPU

- **WHEN** API pod CPU utilization drops below 70%
- **THEN** HPA SHALL gradually scale down to a minimum of 2 replicas

### Requirement: ConfigMap and Secret management

The system SHALL use ConfigMap for non-sensitive configuration and Secret for sensitive data.

#### Scenario: ConfigMap for app config

- **WHEN** the ConfigMap is applied
- **THEN** it SHALL contain DATABASE_HOST, REDIS_HOST, API_PORT, LOG_LEVEL, and other non-sensitive settings

#### Scenario: Secret for credentials

- **WHEN** the Secret is applied
- **THEN** it SHALL contain DATABASE_PASSWORD, JWT_SECRET, REDIS_PASSWORD as base64-encoded values

### Requirement: Namespace isolation

The system SHALL deploy all resources into a dedicated namespace.

#### Scenario: Namespace creation

- **WHEN** the namespace manifest is applied
- **THEN** it SHALL create a `enterprise-todo` namespace for all project resources

### Requirement: Helm Chart packaging

The system SHALL provide a Helm Chart that templates all K8s manifests with configurable values.

#### Scenario: Helm Chart structure

- **WHEN** the Helm Chart is created
- **THEN** it SHALL contain Chart.yaml, values.yaml, and templates/ directory with all K8s manifests as templates

#### Scenario: Multi-environment support

- **WHEN** different values files are used (values-dev.yaml, values-prod.yaml)
- **THEN** Helm SHALL render environment-specific configurations (replica count, resource limits, image tags)

#### Scenario: Helm install

- **WHEN** developer runs `helm install enterprise-todo ./infra/helm/enterprise-todo`
- **THEN** all K8s resources SHALL be created in the target namespace
