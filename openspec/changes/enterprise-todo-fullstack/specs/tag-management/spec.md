## ADDED Requirements

### Requirement: Create a tag

The system SHALL allow authenticated users to create tags with a name (required, unique per user) and color (optional
hex code, default: #6B7280).

#### Scenario: Successful tag creation

- **WHEN** a POST request is sent to `/api/v1/tags` with a valid name
- **THEN** the system SHALL create the tag associated with the current user and return 201

#### Scenario: Duplicate tag name

- **WHEN** a POST request is sent with a tag name that already exists for the current user
- **THEN** the system SHALL return 409 Conflict

### Requirement: List tags

The system SHALL allow authenticated users to list all their tags.

#### Scenario: Successful listing

- **WHEN** a GET request is sent to `/api/v1/tags`
- **THEN** the system SHALL return all tags owned by the current user with their todo counts

### Requirement: Update a tag

The system SHALL allow authenticated users to update their own tag's name and color.

#### Scenario: Successful update

- **WHEN** a PATCH request is sent to `/api/v1/tags/:id` with valid fields
- **THEN** the system SHALL update the tag and return 200

### Requirement: Delete a tag

The system SHALL allow authenticated users to delete their own tags. Deleting a tag SHALL remove all associated TodoTag
relationships.

#### Scenario: Successful deletion

- **WHEN** a DELETE request is sent to `/api/v1/tags/:id`
- **THEN** the system SHALL delete the tag, remove all TodoTag associations, and return 204

### Requirement: Todo-Tag many-to-many association

The system SHALL support associating multiple tags with a todo and multiple todos with a tag through a join table
(TodoTag).

#### Scenario: Add tags to a todo during creation

- **WHEN** a todo is created with tag IDs
- **THEN** the system SHALL create TodoTag records for each tag-todo pair

#### Scenario: Update tags on a todo

- **WHEN** a todo is updated with a new set of tag IDs
- **THEN** the system SHALL replace all existing TodoTag records with the new set (sync operation)
