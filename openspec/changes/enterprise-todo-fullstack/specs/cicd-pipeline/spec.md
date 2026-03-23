## ADDED Requirements

### Requirement: CI pipeline for pull requests

The system SHALL provide a GitHub Actions workflow that runs on every pull request to validate code quality.

#### Scenario: PR triggers CI checks

- **WHEN** a pull request is opened or updated
- **THEN** the CI workflow SHALL run linting (ESLint + ruff), type checking (TypeScript + mypy), unit tests (pytest +
  jest/vitest), and build verification for both frontend and backend

#### Scenario: CI fails on lint errors

- **WHEN** the code has lint errors
- **THEN** the CI workflow SHALL fail and block the PR merge

### Requirement: CD pipeline for main branch

The system SHALL provide a GitHub Actions workflow that builds and deploys on pushes to the main branch.

#### Scenario: Build and push Docker images

- **WHEN** code is pushed to the main branch
- **THEN** the CD workflow SHALL build Docker images for API and Web, tag them with the git SHA, and push to the
  container registry (GHCR)

#### Scenario: Deploy to staging

- **WHEN** Docker images are successfully pushed
- **THEN** the CD workflow SHALL update the K8s deployment in the staging namespace with the new image tag

### Requirement: Caching in CI

The system SHALL use caching to speed up CI/CD pipelines.

#### Scenario: Dependency caching

- **WHEN** the CI pipeline runs
- **THEN** it SHALL cache pnpm store, uv cache, and Docker layers between runs

### Requirement: Environment separation

The system SHALL support separate staging and production environments in CI/CD.

#### Scenario: Staging deployment on main

- **WHEN** code is merged to main
- **THEN** the system SHALL automatically deploy to staging

#### Scenario: Production deployment on tag

- **WHEN** a version tag (e.g., v1.0.0) is pushed
- **THEN** the system SHALL deploy to production after manual approval
