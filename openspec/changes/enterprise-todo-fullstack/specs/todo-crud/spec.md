## ADDED Requirements

### Requirement: Create a todo

The system SHALL allow authenticated users to create a todo with title (required), description (optional), priority
(enum: low/medium/high, default: medium), dueDate (optional), and tag IDs (optional).

#### Scenario: Successful todo creation

- **WHEN** a POST request is sent to `/api/v1/todos` with a valid title and access token
- **THEN** the system SHALL create the todo associated with the current user and return 201 with the full todo object

#### Scenario: Create todo with tags

- **WHEN** a POST request is sent with valid tag IDs in the request body
- **THEN** the system SHALL associate the specified tags with the new todo

#### Scenario: Missing required fields

- **WHEN** a POST request is sent without a title
- **THEN** the system SHALL return 422 with validation error

### Requirement: List todos with pagination and filtering

The system SHALL allow authenticated users to list their own todos with pagination, filtering, and sorting.

#### Scenario: Paginated listing

- **WHEN** a GET request is sent to `/api/v1/todos?page=1&limit=20`
- **THEN** the system SHALL return at most 20 todos for the current user, ordered by createdAt desc by default, with
  total count and pagination metadata

#### Scenario: Filter by status

- **WHEN** a GET request is sent with `?status=completed`
- **THEN** the system SHALL return only todos with status "completed"

#### Scenario: Filter by priority

- **WHEN** a GET request is sent with `?priority=high`
- **THEN** the system SHALL return only todos with priority "high"

#### Scenario: Filter by tag

- **WHEN** a GET request is sent with `?tagId=<uuid>`
- **THEN** the system SHALL return only todos associated with the specified tag

#### Scenario: Sort by different fields

- **WHEN** a GET request is sent with `?sortBy=dueDate&order=asc`
- **THEN** the system SHALL return todos sorted by due date ascending

#### Scenario: Search by title

- **WHEN** a GET request is sent with `?search=keyword`
- **THEN** the system SHALL return todos whose title contains the keyword (case-insensitive)

### Requirement: Get todo detail

The system SHALL allow authenticated users to retrieve a single todo by ID, including its tags and recent activity log.

#### Scenario: Successful retrieval

- **WHEN** a GET request is sent to `/api/v1/todos/:id` with a valid todo ID owned by the current user
- **THEN** the system SHALL return 200 with the full todo object including tags

#### Scenario: Todo not found

- **WHEN** a GET request is sent with a non-existent todo ID
- **THEN** the system SHALL return 404 Not Found

#### Scenario: Access other user's todo

- **WHEN** a GET request is sent with a todo ID belonging to another user
- **THEN** the system SHALL return 404 Not Found (not 403, to avoid information leakage)

### Requirement: Update a todo

The system SHALL allow authenticated users to update their own todo's title, description, priority, dueDate, and tags.

#### Scenario: Successful update

- **WHEN** a PATCH request is sent to `/api/v1/todos/:id` with valid update fields
- **THEN** the system SHALL update only the provided fields, record changes in ActivityLog, and return 200 with the
  updated todo

#### Scenario: Partial update

- **WHEN** a PATCH request is sent with only the title field
- **THEN** the system SHALL update only the title, leaving all other fields unchanged

### Requirement: Delete a todo

The system SHALL allow authenticated users to delete their own todos.

#### Scenario: Successful deletion

- **WHEN** a DELETE request is sent to `/api/v1/todos/:id`
- **THEN** the system SHALL soft-delete (or hard-delete) the todo and return 204 No Content

### Requirement: Change todo status

The system SHALL allow authenticated users to change a todo's status through a dedicated endpoint. Valid statuses:
pending, in_progress, completed, archived.

#### Scenario: Successful status change

- **WHEN** a PATCH request is sent to `/api/v1/todos/:id/status` with `{"status": "completed"}`
- **THEN** the system SHALL update the status, record the change in ActivityLog, and return 200

#### Scenario: Invalid status transition

- **WHEN** a PATCH request is sent with an invalid status value
- **THEN** the system SHALL return 422 with validation error

### Requirement: Batch operations

The system SHALL support batch status updates for multiple todos at once.

#### Scenario: Batch status update

- **WHEN** a PATCH request is sent to `/api/v1/todos/batch/status` with `{"ids": [...], "status": "completed"}`
- **THEN** the system SHALL update all specified todos owned by the current user and return the count of updated items
