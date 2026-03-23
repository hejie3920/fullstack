## ADDED Requirements

### Requirement: Prometheus metrics endpoint

The system SHALL expose a `/metrics` endpoint in the FastAPI backend compatible with Prometheus scraping format.

#### Scenario: Default metrics exposed

- **WHEN** Prometheus scrapes the `/metrics` endpoint
- **THEN** it SHALL receive metrics including: http_requests_total (counter by method, path, status),
  http_request_duration_seconds (histogram), active_connections (gauge), database_query_duration_seconds (histogram)

#### Scenario: Custom business metrics

- **WHEN** the metrics endpoint is scraped
- **THEN** it SHALL include custom metrics: todos_created_total, todos_completed_total, active_users_gauge

### Requirement: Prometheus configuration

The system SHALL provide Prometheus configuration to scrape the API metrics endpoint.

#### Scenario: Scrape config

- **WHEN** Prometheus starts with the provided config
- **THEN** it SHALL scrape the API service every 15 seconds at the `/metrics` path

### Requirement: Grafana dashboard

The system SHALL provide pre-configured Grafana dashboard JSON for monitoring the application.

#### Scenario: Dashboard panels

- **WHEN** the Grafana dashboard is imported
- **THEN** it SHALL display panels for: request rate, error rate, response time (p50/p95/p99), active connections,
  database query time, and todo operation counts

### Requirement: Structured logging with structlog

The system SHALL use structlog to produce JSON-formatted structured logs for all API operations.

#### Scenario: Request logging

- **WHEN** an API request is processed
- **THEN** the system SHALL log a JSON entry with fields: timestamp, level, request_id, method, path, status_code,
  duration_ms, user_id (if authenticated)

#### Scenario: Error logging

- **WHEN** an unhandled exception occurs
- **THEN** the system SHALL log a JSON entry with fields: timestamp, level=error, request_id, exception_type,
  exception_message, traceback

#### Scenario: Log correlation

- **WHEN** multiple log entries belong to the same request
- **THEN** they SHALL share the same request_id for correlation

### Requirement: Health check endpoints for K8s probes

The system SHALL provide liveness and readiness health check endpoints.

#### Scenario: Liveness probe

- **WHEN** a GET request is sent to `/api/v1/health/live`
- **THEN** the system SHALL return 200 if the process is running (does not check dependencies)

#### Scenario: Readiness probe

- **WHEN** a GET request is sent to `/api/v1/health/ready`
- **THEN** the system SHALL return 200 only if PostgreSQL and Redis connections are healthy, otherwise 503

### Requirement: Basic alerting rules

The system SHALL provide Prometheus alerting rules for critical conditions.

#### Scenario: High error rate alert

- **WHEN** the 5xx error rate exceeds 5% of total requests for 5 minutes
- **THEN** Prometheus SHALL fire a HighErrorRate alert

#### Scenario: High latency alert

- **WHEN** the p95 response time exceeds 1 second for 5 minutes
- **THEN** Prometheus SHALL fire a HighLatency alert

#### Scenario: Service down alert

- **WHEN** the API readiness probe fails for 2 minutes
- **THEN** Prometheus SHALL fire a ServiceDown alert
