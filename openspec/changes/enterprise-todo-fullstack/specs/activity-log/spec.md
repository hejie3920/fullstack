## ADDED Requirements

### Requirement: Automatic activity logging on todo changes

The system SHALL automatically record an activity log entry whenever a todo is created, updated, status-changed, or
deleted. The log SHALL capture the userId, todoId, action type, and a JSONB snapshot of changes (before/after values).

#### Scenario: Log on todo creation

- **WHEN** a new todo is created
- **THEN** the system SHALL create an ActivityLog entry with action="created" and changes containing the full new todo
  data

#### Scenario: Log on todo update

- **WHEN** a todo is updated (fields changed)
- **THEN** the system SHALL create an ActivityLog entry with action="updated" and changes containing
  `{"before": {...}, "after": {...}}` for each changed field

#### Scenario: Log on status change

- **WHEN** a todo's status is changed
- **THEN** the system SHALL create an ActivityLog entry with action="status_changed" and changes containing
  `{"from": "pending", "to": "completed"}`

#### Scenario: Log on todo deletion

- **WHEN** a todo is deleted
- **THEN** the system SHALL create an ActivityLog entry with action="deleted" and changes containing the full deleted
  todo data

### Requirement: Query activity logs

The system SHALL allow authenticated users to retrieve activity logs for their todos.

#### Scenario: Get activities for a specific todo

- **WHEN** a GET request is sent to `/api/v1/todos/:id/activities`
- **THEN** the system SHALL return activity logs for that todo, ordered by createdAt desc, with pagination

#### Scenario: JSONB query on changes

- **WHEN** the activity logs are queried
- **THEN** the system SHALL support filtering by action type and use PostgreSQL JSONB operators for efficient querying
