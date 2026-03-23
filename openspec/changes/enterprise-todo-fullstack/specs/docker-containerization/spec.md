## ADDED Requirements

### Requirement: API Dockerfile with multi-stage build

The system SHALL provide a Dockerfile for the FastAPI backend using multi-stage build to minimize final image size.

#### Scenario: Build stage

- **WHEN** the Dockerfile build stage executes
- **THEN** it SHALL use `python:3.12-slim` as base, install uv, copy `pyproject.toml` and `uv.lock`, install
  dependencies, and copy application source

#### Scenario: Runtime stage

- **WHEN** the Dockerfile runtime stage executes
- **THEN** it SHALL use `python:3.12-slim`, copy only the virtual environment and app code from the build stage, run as
  non-root user, and expose port 8000

#### Scenario: Image size optimization

- **WHEN** the final API image is built
- **THEN** it SHALL be less than 200MB and NOT contain build tools, cache files, or development dependencies

### Requirement: Web Dockerfile with multi-stage build

The system SHALL provide a Dockerfile for the Next.js frontend using multi-stage build.

#### Scenario: Build and runtime stages

- **WHEN** the Web Dockerfile is built
- **THEN** it SHALL use `node:20-alpine`, have separate deps/builder/runner stages, use Next.js standalone output, and
  run as non-root user

### Requirement: docker-compose for local development

The system SHALL provide a `docker-compose.yml` that starts the full development environment with a single command.

#### Scenario: Start all services

- **WHEN** developer runs `docker-compose up`
- **THEN** the system SHALL start PostgreSQL (port 5432), Redis (port 6379), FastAPI backend (port 8000), and Next.js
  frontend (port 3000) with proper networking

#### Scenario: Data persistence

- **WHEN** docker-compose services are stopped and restarted
- **THEN** PostgreSQL data SHALL be persisted via named volumes

#### Scenario: Hot reload in development

- **WHEN** source code is modified during development
- **THEN** both the API and Web services SHALL detect changes and auto-reload via volume mounts

#### Scenario: Environment variables

- **WHEN** docker-compose starts services
- **THEN** it SHALL load environment variables from `.env` file and pass them to containers

### Requirement: Health checks in containers

The system SHALL define health checks in Dockerfiles and docker-compose for all services.

#### Scenario: API health check

- **WHEN** the API container is running
- **THEN** Docker SHALL periodically check `/api/v1/health/live` and mark the container as healthy/unhealthy

#### Scenario: PostgreSQL health check

- **WHEN** the PostgreSQL container is running
- **THEN** Docker SHALL check connectivity using `pg_isready`

#### Scenario: Redis health check

- **WHEN** the Redis container is running
- **THEN** Docker SHALL check connectivity using `redis-cli ping`

### Requirement: .dockerignore optimization

The system SHALL include `.dockerignore` files to exclude unnecessary files from build context.

#### Scenario: Excluded files

- **WHEN** Docker build context is sent
- **THEN** `.git`, `node_modules`, `.venv`, `__pycache__`, `.env`, `*.pyc`, and test files SHALL be excluded
