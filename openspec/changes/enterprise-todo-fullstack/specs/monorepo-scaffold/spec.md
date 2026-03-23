## ADDED Requirements

### Requirement: Monorepo workspace configuration

The system SHALL use pnpm workspace to manage frontend packages (`apps/web`, `packages/shared`) and uv to manage the
Python backend (`apps/api`). The root `pnpm-workspace.yaml` SHALL declare `apps/web` and `packages/shared` as workspace
members.

#### Scenario: pnpm workspace resolves shared package

- **WHEN** `apps/web` declares `@enterprise-todo/shared` as a dependency
- **THEN** pnpm SHALL resolve it to the local `packages/shared` package via workspace protocol

#### Scenario: uv manages Python dependencies independently

- **WHEN** developer runs `uv sync` in `apps/api/`
- **THEN** uv SHALL install all Python dependencies defined in `apps/api/pyproject.toml` into a local `.venv`

### Requirement: Root-level development scripts

The root `package.json` SHALL provide unified scripts to start, build, lint, and test both frontend and backend from the
monorepo root.

#### Scenario: Start full development environment

- **WHEN** developer runs `pnpm dev` at monorepo root
- **THEN** the system SHALL start both the Next.js dev server and the FastAPI dev server concurrently

#### Scenario: Run all linters

- **WHEN** developer runs `pnpm lint` at monorepo root
- **THEN** the system SHALL run ESLint for frontend and ruff for backend

### Requirement: Shared TypeScript package

The `packages/shared` package SHALL export TypeScript type definitions and Zod validation schemas that mirror the
backend Pydantic models, ensuring frontend-backend type consistency.

#### Scenario: Shared types are importable by web app

- **WHEN** `apps/web` imports from `@enterprise-todo/shared`
- **THEN** TypeScript SHALL resolve the types correctly and provide autocompletion

### Requirement: Project directory structure

The monorepo SHALL follow the directory layout: `apps/web/` (Next.js), `apps/api/` (FastAPI), `packages/shared/`
(TypeScript types), `infra/` (Docker, K8s, monitoring configs), `scripts/` (utility scripts), `docs/` (learning notes).

#### Scenario: All top-level directories exist after scaffold

- **WHEN** the project is initialized
- **THEN** directories `apps/web`, `apps/api`, `packages/shared`, `infra/docker`, `infra/k8s`, `infra/helm`,
  `infra/monitoring`, `scripts`, `docs` SHALL all exist
