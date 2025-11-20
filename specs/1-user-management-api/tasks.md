# Tasks: User Management API

**Input**: Design documents from `/specs/1-user-management-api/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/openapi.yaml, research.md, quickstart.md

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are omitted per task generation rules.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `app/`, `tests/` at repository root
- Project structure follows constitution: app/api/v1/endpoints, app/core, app/models, app/db, app/schemas

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Initialize Poetry project with pyproject.toml and configure Python 3.10+ requirement
- [X] T002 [P] Add FastAPI dependency with version constraint in pyproject.toml
- [X] T003 [P] Add SQLModel dependency with async support in pyproject.toml
- [X] T004 [P] Add asyncpg (PostgreSQL async driver) dependency in pyproject.toml
- [X] T005 [P] Add python-jose[cryptography] for JWT token handling in pyproject.toml
- [X] T006 [P] Add passlib[bcrypt] for password hashing in pyproject.toml
- [X] T007 [P] Add python-dotenv for environment variable loading in pyproject.toml
- [X] T008 [P] Add pydantic-settings for configuration management in pyproject.toml
- [X] T009 [P] Add alembic for database migrations in pyproject.toml
- [X] T010 [P] Add pytest, pytest-asyncio, and httpx as dev dependencies in pyproject.toml
- [X] T011 Create app/__init__.py (empty file to mark as Python package)
- [X] T012 [P] Create app/api/__init__.py
- [X] T013 [P] Create app/api/v1/__init__.py
- [X] T014 [P] Create app/api/v1/endpoints/__init__.py
- [X] T015 [P] Create app/core/__init__.py
- [X] T016 [P] Create app/models/__init__.py
- [X] T017 [P] Create app/db/__init__.py
- [X] T018 [P] Create app/schemas/__init__.py
- [X] T019 [P] Create tests/__init__.py
- [X] T020 Create .env.example with placeholder environment variables (DATABASE_URL, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES)
- [X] T021 Create .gitignore with Python, Poetry, and environment file exclusions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T022 Implement Pydantic Settings configuration in app/core/config.py (DATABASE_URL, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES with validation)
- [X] T023 Initialize Alembic for async migrations with `alembic init alembic` and configure env.py for async SQLModel
- [X] T024 Create async database engine and session factory in app/db/session.py using asyncpg and connection pool settings (pool_size=20)
- [X] T025 Implement get_db dependency function in app/core/deps.py that yields AsyncSession
- [X] T026 [P] Implement password hashing functions in app/core/security.py (verify_password, get_password_hash using passlib bcrypt with 12 rounds)
- [X] T027 [P] Implement weak password validation in app/core/security.py (load list of common weak passwords and check against it)
- [X] T028 [P] Implement JWT token creation function in app/core/security.py (create_access_token with 1-hour expiration)
- [X] T029 [P] Implement JWT token verification and user extraction in app/core/deps.py (get_current_user dependency using OAuth2PasswordBearer)
- [X] T030 [P] Create Token response schema in app/schemas/token.py (access_token: str, token_type: str)
- [X] T031 Configure Python logging in app/main.py (INFO level, JSON format for production, structured logging for auth events)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Public User Registration (Priority: P1) 🎯 MVP

**Goal**: Enable new users to create accounts with email, password, and full name validation

**Independent Test**: Register a new user via POST /users/signup, verify user created in database with hashed password, validate email format and password strength enforcement, confirm duplicate email rejection

### Implementation for User Story 1

- [X] T032 [P] [US1] Create UserBase model in app/models/user.py with email (max 255) and full_name (max 100) fields
- [X] T033 [P] [US1] Create UserCreate model in app/models/user.py with password field (min 8 characters)
- [X] T034 [P] [US1] Create UserUpdate model in app/models/user.py with optional full_name field
- [X] T035 [US1] Create User table model in app/models/user.py (table=True) with id (UUID), email (unique, indexed), password_hash, full_name, is_active (default True), is_superuser (default False), created_at, updated_at timestamps
- [X] T036 [US1] Generate initial Alembic migration for users table with `alembic revision --autogenerate -m "create users table"`
- [X] T037 [US1] Review and apply migration with `alembic upgrade head` to create users table in database
- [X] T038 [US1] Implement user registration endpoint POST /users/signup in app/api/v1/endpoints/users.py (validate email format, password length, check weak passwords, check duplicate email, hash password, create user, return UserResponse excluding password_hash)
- [X] T039 [US1] Add email normalization to lowercase in registration logic (app/api/v1/endpoints/users.py) for case-insensitive uniqueness
- [X] T040 [US1] Implement logging for successful user registration events in app/api/v1/endpoints/users.py (INFO level with user_id and timestamp)
- [X] T041 [US1] Implement logging for failed registration attempts in app/api/v1/endpoints/users.py (WARNING level with reason: invalid email, weak password, duplicate email)
- [X] T042 [US1] Create FastAPI application instance in app/main.py and include user registration router
- [X] T043 [US1] Create API v1 router aggregation in app/api/v1/router.py that includes users endpoint router

**Checkpoint**: At this point, User Story 1 should be fully functional - users can register accounts, all validations work, duplicate emails prevented, passwords securely hashed

---

## Phase 4: User Story 2 - User Authentication (Priority: P2)

**Goal**: Enable registered users to authenticate and receive JWT access tokens

**Independent Test**: Register a user, authenticate with correct credentials to receive JWT token, verify token works for protected endpoints, test failed login scenarios (wrong password, non-existent email, inactive account)

**Dependencies**: Requires User Story 1 (users must exist to authenticate)

### Implementation for User Story 2

- [X] T044 [US2] Implement login endpoint POST /login/access-token in app/api/v1/endpoints/auth.py (accept OAuth2PasswordRequestForm, verify user exists, verify password, check is_active, generate JWT token, return Token response)
- [X] T045 [US2] Add email normalization to lowercase in login logic (app/api/v1/endpoints/auth.py) for case-insensitive authentication
- [X] T046 [US2] Implement logging for successful login events in app/api/v1/endpoints/auth.py (INFO level with user_id and timestamp)
- [X] T047 [US2] Implement logging for failed login attempts in app/api/v1/endpoints/auth.py (WARNING level with attempted email and failure reason: incorrect password, user not found, inactive account)
- [X] T048 [US2] Include auth router in app/api/v1/router.py aggregation
- [X] T049 [US2] Update app/main.py to include auth endpoints via v1 router

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - users can register and authenticate, JWT tokens are issued and can be verified

---

## Phase 5: User Story 3 - Profile Retrieval and Updates (Priority: P3)

**Goal**: Enable authenticated users to view and update their profile information

**Independent Test**: Register and authenticate a user, retrieve profile with GET /users/me, update full_name with PATCH /users/me, verify changes persist, confirm password_hash never appears in responses, test unauthenticated access rejection

**Dependencies**: Requires User Story 1 (users must exist) and User Story 2 (users must authenticate)

### Implementation for User Story 3

- [X] T050 [P] [US3] Create UserResponse schema in app/models/user.py with all user fields EXCEPT password_hash (id, email, full_name, is_active, is_superuser, created_at, updated_at)
- [X] T051 [US3] Implement GET /users/me endpoint in app/api/v1/endpoints/users.py (use get_current_user dependency, return UserResponse with response_model to filter password_hash)
- [X] T052 [US3] Implement PATCH /users/me endpoint in app/api/v1/endpoints/users.py (use get_current_user dependency, accept UserUpdate, validate full_name not empty, update user.full_name, update updated_at timestamp, return UserResponse)
- [X] T053 [US3] Add validation in PATCH /users/me to prevent users from updating is_active, is_superuser, email, or password_hash fields
- [X] T054 [US3] Implement logging for profile update events in app/api/v1/endpoints/users.py (INFO level with user_id, updated fields, and timestamp)
- [X] T055 [US3] Add error handling for expired JWT tokens in app/core/deps.py get_current_user (return 401 with "Token expired" message)
- [X] T056 [US3] Add error handling for invalid JWT tokens in app/core/deps.py get_current_user (return 401 with "Could not validate credentials" message)

**Checkpoint**: All core user management functions now complete - registration, authentication, profile retrieval and updates all working independently

---

## Phase 6: User Story 4 - System Connectivity Test (Priority: P4)

**Goal**: Provide unprotected health check endpoint for monitoring

**Independent Test**: Call POST /users/open without authentication, verify success response, confirm response time under 100ms

**Dependencies**: None (completely independent, can be implemented anytime)

### Implementation for User Story 4

- [X] T057 [US4] Implement POST /users/open health check endpoint in app/api/v1/endpoints/users.py (no authentication required, return {"status": "ok", "message": "API is available"})

**Checkpoint**: All user stories (1-4) are now independently functional and testable

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final quality checks

- [X] T058 [P] Create comprehensive .env.example documentation with all required environment variables and example values
- [X] T059 [P] Create README.md with project setup instructions, running the API, running migrations, and API documentation link
- [X] T060 [P] Add type hints validation across all modules ensuring Python 3.10+ syntax (str | None instead of Optional[str])
- [X] T061 [P] Review all endpoints to ensure response_model is used and password_hash is never exposed
- [X] T062 [P] Add error handling for database connection failures in app/db/session.py with appropriate logging
- [X] T063 [P] Add error handling for configuration validation failures in app/core/config.py with clear error messages
- [X] T064 [P] Create tests/conftest.py with fixtures for test database (SQLite in-memory), AsyncClient, and test user creation
- [X] T065 [P] Implement test for user registration happy path in tests/test_users.py
- [X] T066 [P] Implement test for user registration with invalid email in tests/test_users.py
- [X] T067 [P] Implement test for user registration with weak password in tests/test_users.py
- [X] T068 [P] Implement test for user registration with duplicate email in tests/test_users.py
- [X] T069 [P] Implement test for successful login in tests/test_auth.py
- [X] T070 [P] Implement test for login with incorrect password in tests/test_auth.py
- [X] T071 [P] Implement test for GET /users/me with valid token in tests/test_users.py
- [X] T072 [P] Implement test for GET /users/me without authentication in tests/test_users.py
- [X] T073 [P] Implement test for PATCH /users/me profile update in tests/test_users.py
- [X] T074 [P] Implement test for health check endpoint in tests/test_users.py
- [X] T075 Verify quickstart.md scenarios can be executed successfully against running API
- [X] T076 Run full test suite with `pytest` and verify all tests pass
- [X] T077 Check that all security logging requirements are met (auth events, errors logged with appropriate context)
- [X] T078 Verify database indexes exist on email column with database inspection query
- [X] T079 Performance test registration endpoint with 100 concurrent requests to verify <2 second response time
- [X] T080 Performance test authentication endpoint to verify <1 second response time
- [X] T081 Performance test health check endpoint to verify <100ms response time

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on Foundational phase + User Story 1 (users must exist)
- **User Story 3 (Phase 5)**: Depends on Foundational phase + User Story 1 + User Story 2 (need users and auth)
- **User Story 4 (Phase 6)**: Depends only on Foundational phase (independent of other stories)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

```
Foundational (Phase 2)
    ├── User Story 1 (Phase 3) - Public User Registration [MVP]
    │   └── User Story 2 (Phase 4) - User Authentication
    │       └── User Story 3 (Phase 5) - Profile Retrieval and Updates
    └── User Story 4 (Phase 6) - System Connectivity Test [Independent]
```

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P2)**: Can start after User Story 1 - Requires users to exist
- **User Story 3 (P3)**: Can start after User Story 2 - Requires authentication
- **User Story 4 (P4)**: Can start after Foundational - Independent of all other stories

### Within Each User Story

- **User Story 1**: Models (T032-T035) → Migration (T036-T037) → Endpoint (T038-T043)
- **User Story 2**: Endpoint implementation (T044-T045) → Logging (T046-T047) → Integration (T048-T049)
- **User Story 3**: Response schema (T050) → GET endpoint (T051) → PATCH endpoint (T052-T054) → Error handling (T055-T056)
- **User Story 4**: Single endpoint (T057)

### Parallel Opportunities

**Setup Phase (Phase 1)**:
- All dependency additions (T002-T010) can run in parallel
- All __init__.py file creations (T012-T019) can run in parallel

**Foundational Phase (Phase 2)**:
- T026 (password hashing), T027 (weak password validation), T028 (JWT creation) can run in parallel
- T029 (JWT verification), T030 (Token schema), T031 (logging config) can run in parallel after auth infrastructure ready

**User Story 1 (Phase 3)**:
- Model creation tasks (T032-T034) can run in parallel
- Logging tasks (T040-T041) can run in parallel

**User Story 3 (Phase 5)**:
- T050 (UserResponse schema) can be created in parallel with endpoint work

**Polish Phase (Phase 7)**:
- All test implementation tasks (T064-T074) can run in parallel
- All performance test tasks (T079-T081) can run in parallel
- Documentation tasks (T058-T059) can run in parallel with testing

---

## Parallel Example: Foundational Phase

```bash
# Launch core infrastructure tasks together:
Task: "Implement password hashing functions in app/core/security.py"
Task: "Implement weak password validation in app/core/security.py"
Task: "Implement JWT token creation function in app/core/security.py"

# These can proceed simultaneously as they work on different functions
```

## Parallel Example: User Story 1

```bash
# Launch model creation together:
Task: "Create UserBase model in app/models/user.py"
Task: "Create UserCreate model in app/models/user.py"
Task: "Create UserUpdate model in app/models/user.py"

# All three models can be created simultaneously in the same file
```

## Parallel Example: Polish Phase

```bash
# Launch all test implementations together:
Task: "Implement test for user registration happy path in tests/test_users.py"
Task: "Implement test for successful login in tests/test_auth.py"
Task: "Implement test for GET /users/me with valid token in tests/test_users.py"
Task: "Implement test for PATCH /users/me profile update in tests/test_users.py"
Task: "Implement test for health check endpoint in tests/test_users.py"

# All tests are independent and can be written in parallel
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T021)
2. Complete Phase 2: Foundational (T022-T031) - CRITICAL
3. Complete Phase 3: User Story 1 (T032-T043)
4. **STOP and VALIDATE**: Test user registration independently
5. Deploy/demo if ready

**MVP Deliverable**: Users can register accounts with full validation (email format, password strength, duplicate prevention)

### Incremental Delivery

1. **Foundation**: Complete Setup + Foundational → Database, auth infrastructure ready
2. **Milestone 1 (MVP)**: Add User Story 1 → Test independently → Deploy/Demo
3. **Milestone 2**: Add User Story 2 → Test independently → Deploy/Demo (users can now register AND login)
4. **Milestone 3**: Add User Story 3 → Test independently → Deploy/Demo (full user management)
5. **Milestone 4**: Add User Story 4 → Test independently → Deploy/Demo (monitoring capability)
6. **Milestone 5**: Add Polish phase → Final testing → Production-ready

Each milestone adds value without breaking previous functionality.

### Parallel Team Strategy

With multiple developers:

1. **Team completes Setup + Foundational together** (critical path)
2. Once Foundational is done:
   - **Developer A**: User Story 1 (Registration) [Blocking for Story 2]
   - **Developer B**: User Story 4 (Health Check) [Independent - can start immediately]
3. After User Story 1 complete:
   - **Developer A**: User Story 2 (Authentication) [Blocking for Story 3]
   - **Developer B**: Polish phase tests
4. After User Story 2 complete:
   - **Developer A**: User Story 3 (Profile Management)
   - **Developer B**: Continue polish phase
5. Final integration and performance testing

---

## Task Count Summary

- **Total Tasks**: 81
- **Phase 1 (Setup)**: 21 tasks
- **Phase 2 (Foundational)**: 10 tasks
- **Phase 3 (User Story 1 - P1)**: 12 tasks
- **Phase 4 (User Story 2 - P2)**: 6 tasks
- **Phase 5 (User Story 3 - P3)**: 7 tasks
- **Phase 6 (User Story 4 - P4)**: 1 task
- **Phase 7 (Polish)**: 24 tasks

**Parallelizable Tasks**: 48 tasks marked with [P] (59% of total)

**MVP Scope** (Recommended): Phase 1 + Phase 2 + Phase 3 = 43 tasks (User Registration only)

**Full Feature**: All 81 tasks

---

## Notes

- [P] tasks work on different files or independent functionality, can be executed in parallel
- [Story] labels map tasks to specific user stories for traceability
- Each user story phase is independently completable and testable
- Foundational phase is critical path - must complete before any user story work
- User Story 2 depends on User Story 1 (users must exist to authenticate)
- User Story 3 depends on User Stories 1 and 2 (users must exist and authenticate)
- User Story 4 is independent and can be implemented anytime after Foundational
- Commit after completing each user story phase for clean history
- Stop at any checkpoint to validate story independently
- Avoid cross-story dependencies that break independence
