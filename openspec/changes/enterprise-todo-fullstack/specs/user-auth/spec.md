## ADDED Requirements

### Requirement: User registration

The system SHALL allow new users to register with email, password, and display name. Passwords SHALL be hashed using
bcrypt before storage. Email SHALL be unique across all users.

#### Scenario: Successful registration

- **WHEN** a POST request is sent to `/api/v1/auth/register` with valid email, password (min 8 chars), and name
- **THEN** the system SHALL create a new user, return 201 with user info (excluding password), and issue an access
  token + refresh token

#### Scenario: Duplicate email registration

- **WHEN** a POST request is sent to `/api/v1/auth/register` with an email that already exists
- **THEN** the system SHALL return 409 Conflict with an error message

#### Scenario: Invalid registration data

- **WHEN** a POST request is sent with missing or invalid fields (e.g., password < 8 chars, invalid email format)
- **THEN** the system SHALL return 422 with validation error details

### Requirement: User login

The system SHALL authenticate users via email and password, returning a JWT access token (15min TTL) and a refresh token
(7d TTL).

#### Scenario: Successful login

- **WHEN** a POST request is sent to `/api/v1/auth/login` with valid credentials
- **THEN** the system SHALL return 200 with an access token in the response body and set a refresh token as an httpOnly
  cookie

#### Scenario: Invalid credentials

- **WHEN** a POST request is sent with incorrect email or password
- **THEN** the system SHALL return 401 Unauthorized without revealing which field is wrong

### Requirement: Token refresh

The system SHALL allow refreshing an expired access token using a valid refresh token.

#### Scenario: Successful token refresh

- **WHEN** a POST request is sent to `/api/v1/auth/refresh` with a valid refresh token cookie
- **THEN** the system SHALL return a new access token and rotate the refresh token

#### Scenario: Expired refresh token

- **WHEN** a POST request is sent with an expired or invalid refresh token
- **THEN** the system SHALL return 401 and the user MUST re-login

### Requirement: User logout

The system SHALL invalidate the current access token by adding it to a Redis blacklist.

#### Scenario: Successful logout

- **WHEN** a POST request is sent to `/api/v1/auth/logout` with a valid access token
- **THEN** the system SHALL add the token's JTI to Redis blacklist (TTL = token remaining lifetime), clear the refresh
  token cookie, and return 200

#### Scenario: Blacklisted token rejected

- **WHEN** any authenticated request is made with a blacklisted access token
- **THEN** the system SHALL return 401 Unauthorized

### Requirement: Get current user profile

The system SHALL expose an endpoint to retrieve the authenticated user's profile information.

#### Scenario: Successful profile retrieval

- **WHEN** a GET request is sent to `/api/v1/users/me` with a valid access token
- **THEN** the system SHALL return 200 with user id, email, name, avatar, createdAt

#### Scenario: Unauthenticated request

- **WHEN** a GET request is sent without a valid access token
- **THEN** the system SHALL return 401 Unauthorized
