## ADDED Requirements

### Requirement: WebSocket connection for todo updates

The system SHALL provide a WebSocket endpoint at `/ws/todos` that broadcasts real-time todo changes to connected
clients.

#### Scenario: Client connects to WebSocket

- **WHEN** an authenticated client connects to `/ws/todos` with a valid JWT token as query parameter
- **THEN** the system SHALL accept the connection and associate it with the user

#### Scenario: Broadcast on todo creation

- **WHEN** a new todo is created via the REST API
- **THEN** the system SHALL broadcast a `todo:created` event with the new todo data to all connected clients of that
  user

#### Scenario: Broadcast on todo update

- **WHEN** a todo is updated or its status changes
- **THEN** the system SHALL broadcast a `todo:updated` event with the updated todo data

#### Scenario: Broadcast on todo deletion

- **WHEN** a todo is deleted
- **THEN** the system SHALL broadcast a `todo:deleted` event with the todo ID

#### Scenario: Connection authentication

- **WHEN** a client attempts to connect without a valid token
- **THEN** the system SHALL reject the WebSocket connection with code 4001

#### Scenario: Graceful disconnection

- **WHEN** a client disconnects (intentionally or due to network issues)
- **THEN** the system SHALL clean up the connection resources without affecting other clients
