## ADDED Requirements

### Requirement: Authentication pages

The system SHALL provide login and registration pages using Next.js App Router.

#### Scenario: Login page

- **WHEN** user navigates to `/login`
- **THEN** the system SHALL display a login form with email and password fields, a submit button, and a link to the
  registration page

#### Scenario: Registration page

- **WHEN** user navigates to `/register`
- **THEN** the system SHALL display a registration form with name, email, password, and confirm password fields

#### Scenario: Client-side validation

- **WHEN** user submits a form with invalid data
- **THEN** the system SHALL show inline validation errors using Zod schemas from the shared package

#### Scenario: Redirect after login

- **WHEN** user successfully logs in
- **THEN** the system SHALL store the access token and redirect to `/dashboard`

### Requirement: TodoList dashboard

The system SHALL provide a dashboard page displaying the user's todos with filtering, sorting, and CRUD operations.

#### Scenario: Dashboard page

- **WHEN** an authenticated user navigates to `/dashboard`
- **THEN** the system SHALL display a list of their todos with status indicators, priority badges, tags, and due dates

#### Scenario: Create todo inline

- **WHEN** user clicks "Add Todo" and fills in the form
- **THEN** the system SHALL create the todo via API and optimistically update the UI

#### Scenario: Filter and sort

- **WHEN** user applies filters (status, priority, tag) or changes sort order
- **THEN** the system SHALL update the todo list accordingly

#### Scenario: Status toggle

- **WHEN** user clicks on a todo's checkbox
- **THEN** the system SHALL toggle the status between pending and completed via API

### Requirement: Protected routes

The system SHALL protect authenticated routes and redirect unauthenticated users to login.

#### Scenario: Unauthenticated access to dashboard

- **WHEN** an unauthenticated user navigates to `/dashboard`
- **THEN** the system SHALL redirect them to `/login`

#### Scenario: Token refresh on expiry

- **WHEN** an API request returns 401 due to expired access token
- **THEN** the system SHALL attempt to refresh the token using the refresh token cookie, retry the request, and redirect
  to login only if refresh also fails

### Requirement: API client

The system SHALL provide a centralized API client (using fetch or axios) with automatic token attachment and error
handling.

#### Scenario: Automatic token attachment

- **WHEN** an API request is made from the frontend
- **THEN** the client SHALL automatically attach the access token in the Authorization header

#### Scenario: Error handling

- **WHEN** an API request fails
- **THEN** the client SHALL parse the error response and display a user-friendly toast notification
