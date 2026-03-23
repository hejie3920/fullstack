## ADDED Requirements

### Requirement: SQLAlchemy 2.0 data models

The system SHALL define SQLAlchemy 2.0 mapped classes for User, Todo, Tag, TodoTag (join table), and ActivityLog using
the DeclarativeBase with type annotations.

#### Scenario: User model definition

- **WHEN** the User model is defined
- **THEN** it SHALL include columns: id (UUID, PK), email (unique, indexed), password_hash (string), name (string),
  avatar (string, nullable), created_at (timestamp with timezone), updated_at (timestamp with timezone, auto-update)

#### Scenario: Todo model definition

- **WHEN** the Todo model is defined
- **THEN** it SHALL include columns: id (UUID, PK), title (string, not null), description (text, nullable), user_id
  (UUID, FK to User, indexed), status (enum: pending/in_progress/completed/archived, default: pending), priority (enum:
  low/medium/high, default: medium), due_date (timestamp, nullable), metadata (JSONB, nullable), created_at (timestamp),
  updated_at (timestamp)

#### Scenario: Tag model definition

- **WHEN** the Tag model is defined
- **THEN** it SHALL include columns: id (UUID, PK), name (string, not null), color (string, default: "#6B7280"), user_id
  (UUID, FK to User), with a unique constraint on (name, user_id)

#### Scenario: TodoTag join table

- **WHEN** the TodoTag model is defined
- **THEN** it SHALL include columns: todo_id (UUID, FK to Todo, PK), tag_id (UUID, FK to Tag, PK) forming a composite
  primary key

#### Scenario: ActivityLog model definition

- **WHEN** the ActivityLog model is defined
- **THEN** it SHALL include columns: id (UUID, PK), todo_id (UUID, FK to Todo, indexed), user_id (UUID, FK to User),
  action (enum: created/updated/status_changed/deleted), changes (JSONB, not null), created_at (timestamp)

### Requirement: Database indexes for performance

The system SHALL create appropriate indexes to support 1000 QPS query patterns.

#### Scenario: Composite index on todos

- **WHEN** the Todo table is created
- **THEN** there SHALL be a composite index on (user_id, status) and (user_id, created_at) for efficient filtered
  listing

#### Scenario: Index on activity logs

- **WHEN** the ActivityLog table is created
- **THEN** there SHALL be an index on (todo_id, created_at) for efficient activity log queries

#### Scenario: GIN index on JSONB columns

- **WHEN** the ActivityLog table is created
- **THEN** there SHALL be a GIN index on the changes column for efficient JSONB queries

### Requirement: Alembic migration management

The system SHALL use Alembic to manage database schema migrations with auto-generation support.

#### Scenario: Generate migration from model changes

- **WHEN** developer runs `alembic revision --autogenerate -m "description"`
- **THEN** Alembic SHALL detect model changes and generate a migration file

#### Scenario: Apply migrations

- **WHEN** developer runs `alembic upgrade head`
- **THEN** all pending migrations SHALL be applied to the database in order

#### Scenario: Rollback migration

- **WHEN** developer runs `alembic downgrade -1`
- **THEN** the last migration SHALL be reverted

### Requirement: Async database session management

The system SHALL use async SQLAlchemy sessions with proper lifecycle management via FastAPI dependency injection.

#### Scenario: Session per request

- **WHEN** an API request is processed
- **THEN** a new async database session SHALL be created, injected via `Depends(get_db)`, and automatically closed after
  the request completes

#### Scenario: Connection pooling

- **WHEN** the database engine is created
- **THEN** it SHALL use asyncpg with connection pool settings: pool_size=20, max_overflow=10, pool_timeout=30
