## ADDED Requirements

### Requirement: Async job queue with arq

The system SHALL use arq (async Redis queue) to process background tasks asynchronously.

#### Scenario: Queue a todo due date reminder

- **WHEN** a todo is created or updated with a due date
- **THEN** the system SHALL enqueue a reminder job scheduled to execute 1 hour before the due date

#### Scenario: Worker processes jobs

- **WHEN** the arq worker is running
- **THEN** it SHALL pick up queued jobs, execute them, and handle retries on failure (max 3 retries with exponential
  backoff)

#### Scenario: Job failure handling

- **WHEN** a job fails after all retry attempts
- **THEN** the system SHALL log the failure with full context and mark the job as failed

### Requirement: Activity log cleanup job

The system SHALL provide a scheduled job to clean up old activity logs.

#### Scenario: Scheduled cleanup

- **WHEN** the cleanup cron job runs daily
- **THEN** it SHALL delete ActivityLog entries older than 90 days

### Requirement: arq worker as separate process

The arq worker SHALL run as a separate process/container from the API server.

#### Scenario: Independent scaling

- **WHEN** the system is deployed
- **THEN** the arq worker SHALL be deployable and scalable independently from the API server
