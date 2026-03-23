## ADDED Requirements

### Requirement: Todo list caching with Cache-Aside pattern

The system SHALL cache todo list query results in Redis using the Cache-Aside pattern. Cache keys SHALL include the user
ID and query parameters.

#### Scenario: Cache miss - fetch from database

- **WHEN** a todo list request is made and no cached result exists in Redis
- **THEN** the system SHALL query PostgreSQL, store the result in Redis with TTL 30 seconds, and return the result

#### Scenario: Cache hit - return cached data

- **WHEN** a todo list request is made and a valid cached result exists
- **THEN** the system SHALL return the cached result without querying PostgreSQL

#### Scenario: Cache invalidation on write

- **WHEN** a todo is created, updated, or deleted
- **THEN** the system SHALL invalidate all cached todo list entries for that user (delete matching Redis keys)

### Requirement: JWT blacklist in Redis

The system SHALL maintain a JWT blacklist in Redis to support token revocation on logout.

#### Scenario: Add token to blacklist

- **WHEN** a user logs out
- **THEN** the system SHALL store the token's JTI in Redis with a TTL equal to the token's remaining lifetime

#### Scenario: Check blacklist on each request

- **WHEN** an authenticated request is received
- **THEN** the system SHALL check Redis for the token's JTI before processing the request

### Requirement: API rate limiting using Redis

The system SHALL implement rate limiting using Redis counters with sliding window algorithm.

#### Scenario: Rate limit not exceeded

- **WHEN** a user makes requests within the rate limit (100 requests per minute)
- **THEN** the system SHALL process the request and include `X-RateLimit-Remaining` header

#### Scenario: Rate limit exceeded

- **WHEN** a user exceeds 100 requests per minute
- **THEN** the system SHALL return 429 Too Many Requests with `Retry-After` header

### Requirement: User profile caching

The system SHALL cache user profile data in Redis with a TTL of 5 minutes.

#### Scenario: Profile cache hit

- **WHEN** the user profile is needed for request processing and exists in cache
- **THEN** the system SHALL use the cached profile instead of querying the database

#### Scenario: Profile cache invalidation

- **WHEN** a user updates their profile
- **THEN** the system SHALL invalidate the cached profile entry
