## 1. Monorepo Scaffold (Phase 1 - Week 1)

- [x] 1.1 Initialize git repo, create root `package.json` with workspace scripts (`dev`, `build`, `lint`, `test`)
- [x] 1.2 Create `pnpm-workspace.yaml` declaring `apps/web` and `packages/shared` as workspace members
- [x] 1.3 Create directory structure: `apps/api/`, `apps/web/`, `packages/shared/`, `infra/docker/`, `infra/k8s/`,
      `infra/helm/`, `infra/monitoring/`, `scripts/`, `docs/`
- [x] 1.4 Initialize `apps/api/` with uv: `pyproject.toml` with FastAPI, SQLAlchemy, Alembic, Pydantic, uvicorn, etc.
- [x] 1.5 Initialize `apps/web/` with Next.js 14+ (App Router), TypeScript, Tailwind CSS
- [x] 1.6 Initialize `packages/shared/` with TypeScript, Zod, and proper `package.json` exporting types
- [x] 1.7 Create root `.gitignore`, `.editorconfig`, `README.md`
- [x] 1.8 Verify `pnpm dev` at root starts both frontend and backend concurrently

## 2. Database Schema & Models (Phase 1 - Week 2)

- [x] 2.1 Create `apps/api/app/database.py` with async SQLAlchemy engine (asyncpg driver), session factory, and `get_db`
      dependency
- [x] 2.2 Create SQLAlchemy 2.0 model: `User` (id UUID, email unique, password_hash, name, avatar, created_at,
      updated_at)
- [x] 2.3 Create SQLAlchemy 2.0 model: `Todo` (id UUID, title, description, user_id FK, status enum, priority enum,
      due_date, metadata JSONB, created_at, updated_at)
- [x] 2.4 Create SQLAlchemy 2.0 model: `Tag` (id UUID, name, color, user_id FK, unique constraint on name+user_id)
- [x] 2.5 Create SQLAlchemy 2.0 model: `TodoTag` join table (todo_id FK, tag_id FK, composite PK)
- [x] 2.6 Create SQLAlchemy 2.0 model: `ActivityLog` (id UUID, todo_id FK, user_id FK, action enum, changes JSONB,
      created_at)
- [x] 2.7 Add composite indexes: (user_id, status), (user_id, created_at) on Todo; (todo_id, created_at) on ActivityLog;
      GIN index on ActivityLog.changes
- [x] 2.8 Initialize Alembic with async support, configure `alembic.ini` and `env.py`
- [ ] 2.9 Generate and run initial migration (`alembic revision --autogenerate` + `alembic upgrade head`)
- [x] 2.10 Create `scripts/seed.py` to populate sample data for development

## 3. FastAPI Core & Config (Phase 1 - Week 1-2)

- [x] 3.1 Create `apps/api/app/config.py` using pydantic-settings for environment variable management (DATABASE_URL,
      REDIS_URL, JWT_SECRET, etc.)
- [x] 3.2 Create `apps/api/app/main.py` with FastAPI app, CORS middleware, lifespan events (DB/Redis connection setup
      and teardown)
- [x] 3.3 Create `apps/api/app/core/exceptions.py` with custom exception classes and global exception handlers
- [x] 3.4 Create `apps/api/app/api/deps.py` with dependency injection functions: `get_db`, `get_current_user`,
      `get_redis`
- [x] 3.5 Create Pydantic schemas in `apps/api/app/schemas/`: `user.py`, `todo.py`, `tag.py`, `auth.py` with
      request/response models

## 4. User Authentication (Phase 1 - Week 3)

- [x] 4.1 Create `apps/api/app/core/security.py`: password hashing (bcrypt), JWT creation (access + refresh), JWT
      verification
- [x] 4.2 Create `apps/api/app/services/auth.py`: register, login, refresh token, logout logic
- [x] 4.3 Create `apps/api/app/api/v1/auth.py` router: POST `/register`, POST `/login`, POST `/refresh`, POST `/logout`
- [x] 4.4 Create `apps/api/app/api/v1/users.py` router: GET `/me`, PATCH `/me`
- [x] 4.5 Implement JWT guard dependency in `deps.py` that checks Redis blacklist before allowing access
- [ ] 4.6 Write pytest tests for auth endpoints: register, login, refresh, logout, protected route access

## 5. Todo CRUD (Phase 1 - Week 2)

- [x] 5.1 Create `apps/api/app/services/todo.py`: create, list (with pagination/filter/sort/search), get detail, update,
      delete, change status, batch operations
- [x] 5.2 Create `apps/api/app/api/v1/todos.py` router: full CRUD endpoints as defined in spec
- [x] 5.3 Implement pagination response model with total count, page, limit, items
- [x] 5.4 Implement filtering by status, priority, tag, and text search (ILIKE)
- [x] 5.5 Implement sorting by createdAt, dueDate, priority
- [x] 5.6 Implement batch status update endpoint
- [ ] 5.7 Write pytest tests for all todo CRUD operations

## 6. Tag Management (Phase 1 - Week 2)

- [x] 6.1 Create `apps/api/app/services/tag.py`: create, list (with todo counts), update, delete with cascade
- [x] 6.2 Create `apps/api/app/api/v1/tags.py` router: CRUD endpoints
- [x] 6.3 Implement Todo-Tag sync on todo create/update (replace all tags)
- [ ] 6.4 Write pytest tests for tag CRUD and todo-tag associations

## 7. Activity Log (Phase 1 - Week 2-3)

- [x] 7.1 Create `apps/api/app/services/activity.py`: create log entry, query logs with pagination
- [x] 7.2 Integrate automatic logging into todo service (create, update, status_change, delete)
- [x] 7.3 Create `apps/api/app/api/v1/todos.py` sub-route: GET `/:id/activities`
- [x] 7.4 Implement JSONB filtering by action type using PostgreSQL operators
- [ ] 7.5 Write pytest tests for activity log creation and queries

## 8. Redis Caching (Phase 1 - Week 3)

- [x] 8.1 Create `apps/api/app/core/redis.py`: async Redis connection setup using redis.asyncio
- [x] 8.2 Create `apps/api/app/services/cache.py`: generic cache get/set/delete helpers
- [x] 8.3 Implement Cache-Aside pattern for todo list queries (TTL 30s, key includes user_id + query params)
- [x] 8.4 Implement cache invalidation on todo write operations (create, update, delete)
- [x] 8.5 Implement JWT blacklist check in auth guard dependency
- [x] 8.6 Implement API rate limiting middleware using Redis INCR + EXPIRE (100 req/min per user)
- [x] 8.7 Implement user profile caching (TTL 5min) with invalidation on profile update
- [ ] 8.8 Write pytest tests for caching behavior (mock Redis or use testcontainers)

## 9. Docker Containerization (Phase 2 - Week 4-5)

- [x] 9.1 Create `apps/api/Dockerfile` with multi-stage build (builder → runner), non-root user, port 8000
- [x] 9.2 Create `apps/web/Dockerfile` with multi-stage build (deps → builder → runner), Next.js standalone output
- [x] 9.3 Create `apps/api/.dockerignore` and `apps/web/.dockerignore`
- [x] 9.4 Create `infra/docker/docker-compose.yml` with services: postgres, redis, api, web
- [x] 9.5 Configure volume mounts for hot-reload in development mode
- [x] 9.6 Configure named volumes for PostgreSQL data persistence
- [x] 9.7 Add health checks for all services in docker-compose
- [x] 9.8 Create `.env.example` with all required environment variables
- [ ] 9.9 Verify `docker-compose up` starts entire stack and all services are healthy
- [ ] 9.10 Verify image sizes are optimized (API < 200MB, Web < 150MB)

## 10. Health Check Endpoints (Phase 2)

- [x] 10.1 Create `apps/api/app/api/v1/health.py` router: GET `/live` (always 200), GET `/ready` (checks PG + Redis)
- [x] 10.2 Register health router in main app (no auth required)

## 11. Structured Logging (Phase 2-3)

- [x] 11.1 Install and configure structlog in `apps/api/app/core/logging.py` with JSON output
- [x] 11.2 Create logging middleware that logs request_id, method, path, status, duration for every request
- [x] 11.3 Add request_id generation and propagation (uuid per request)
- [x] 11.4 Integrate structlog with error handler to log exceptions with traceback

## 12. Kubernetes Deployment (Phase 3 - Week 6-9)

- [x] 12.1 Create `infra/k8s/namespace.yaml` for `enterprise-todo` namespace
- [x] 12.2 Create `infra/k8s/configmap.yaml` with non-sensitive app config
- [x] 12.3 Create `infra/k8s/secret.yaml` with base64-encoded sensitive values
- [x] 12.4 Create `infra/k8s/postgres-statefulset.yaml` with PVC (1Gi)
- [x] 12.5 Create `infra/k8s/postgres-service.yaml` (ClusterIP, port 5432)
- [x] 12.6 Create `infra/k8s/redis-deployment.yaml` and `redis-service.yaml`
- [x] 12.7 Create `infra/k8s/api-deployment.yaml` (3 replicas, resource requests/limits, probes, env from
      ConfigMap/Secret)
- [x] 12.8 Create `infra/k8s/api-service.yaml` (ClusterIP, port 8000)
- [x] 12.9 Create `infra/k8s/web-deployment.yaml` (2 replicas) and `web-service.yaml`
- [x] 12.10 Create `infra/k8s/ingress.yaml` with Nginx Ingress Controller, path-based routing
- [x] 12.11 Create `infra/k8s/hpa.yaml` for API (min 2, max 10, CPU target 70%)
- [ ] 12.12 Verify deployment on Minikube/Kind: `kubectl apply -k infra/k8s/`
- [ ] 12.13 Test Ingress routing: `/api/*` → API, `/*` → Web

## 13. Helm Chart (Phase 3 - Week 9)

- [ ] 13.1 Create `infra/helm/enterprise-todo/Chart.yaml` and `values.yaml`
- [ ] 13.2 Template all K8s manifests into `templates/` directory with Helm values
- [ ] 13.3 Create `values-dev.yaml` and `values-prod.yaml` for environment-specific overrides
- [ ] 13.4 Verify `helm install enterprise-todo ./infra/helm/enterprise-todo` deploys successfully
- [ ] 13.5 Verify `helm upgrade` and `helm rollback` work correctly

## 14. CI/CD Pipeline (Phase 4 - Week 10)

- [ ] 14.1 Create `.github/workflows/ci.yml`: trigger on PR, run lint (ESLint + ruff), type check, unit tests, build
- [ ] 14.2 Configure caching in CI: pnpm store, uv cache, Docker layers
- [ ] 14.3 Create `.github/workflows/cd.yml`: trigger on main push, build + push Docker images to GHCR
- [ ] 14.4 Add staging deployment step using kubectl set image or Helm upgrade
- [ ] 14.5 Add production deployment on version tag with manual approval gate

## 15. Prometheus & Grafana Monitoring (Phase 4 - Week 11)

- [ ] 15.1 Install prometheus-fastapi-instrumentator (or prometheus_client) and expose `/metrics` endpoint
- [ ] 15.2 Add custom business metrics: todos_created_total, todos_completed_total, active_users_gauge
- [ ] 15.3 Create `infra/monitoring/prometheus/prometheus.yml` with scrape config for API service
- [ ] 15.4 Create Prometheus alerting rules: HighErrorRate, HighLatency, ServiceDown
- [ ] 15.5 Create Grafana dashboard JSON: request rate, error rate, p50/p95/p99 latency, DB query time, business metrics
- [ ] 15.6 Add Prometheus + Grafana to docker-compose for local monitoring stack

## 16. Frontend Application (Phase 1-3)

- [ ] 16.1 Create authentication pages: `/login` and `/register` with form validation using Zod from shared package
- [ ] 16.2 Create API client in `apps/web/src/lib/api.ts` with automatic token attachment and refresh logic
- [ ] 16.3 Create auth context/store: token storage, login/logout state, auto-refresh
- [ ] 16.4 Create middleware for protected routes (redirect to `/login` if unauthenticated)
- [ ] 16.5 Create TodoList dashboard page at `/dashboard` with list view
- [ ] 16.6 Implement todo CRUD UI: create form, inline edit, delete with confirmation
- [ ] 16.7 Implement filtering (status, priority, tag) and sorting controls
- [ ] 16.8 Implement tag management UI (create, assign to todos)
- [ ] 16.9 Add optimistic updates for status toggles
- [ ] 16.10 Create shared Zod schemas in `packages/shared` matching backend Pydantic models

## 17. WebSocket Real-time Sync (Phase 5)

- [ ] 17.1 Create `apps/api/app/websocket/manager.py`: connection manager class tracking user connections
- [ ] 17.2 Create `apps/api/app/websocket/todos.py`: WebSocket endpoint at `/ws/todos` with JWT auth from query param
- [ ] 17.3 Integrate WebSocket broadcasts into todo service (create, update, delete events)
- [ ] 17.4 Create frontend WebSocket hook `useWebSocket` that connects, listens, and updates UI in real-time
- [ ] 17.5 Handle reconnection logic on frontend (exponential backoff)

## 18. Background Jobs (Phase 5)

- [ ] 18.1 Create `apps/api/app/workers/tasks.py` with arq worker settings and task definitions
- [ ] 18.2 Implement todo due date reminder task (enqueue on todo create/update with dueDate)
- [ ] 18.3 Implement daily activity log cleanup task (delete entries older than 90 days)
- [ ] 18.4 Create separate Dockerfile/docker-compose service for arq worker
- [ ] 18.5 Add arq worker to K8s deployment as a separate Deployment

## 19. Performance Testing & Optimization (Phase 5)

- [ ] 19.1 Create k6 load test script targeting key API endpoints (list todos, create todo, login)
- [ ] 19.2 Run load test and verify 1000 QPS handling with acceptable latency (p95 < 200ms)
- [ ] 19.3 Analyze slow queries using PostgreSQL EXPLAIN ANALYZE, optimize indexes if needed
- [ ] 19.4 Tune connection pool settings based on load test results
- [ ] 19.5 Document performance tuning findings in `docs/phase-5-advanced.md`
