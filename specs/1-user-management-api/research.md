# Research & Technology Decisions: User Management API

**Feature**: User Management API
**Date**: 2025-11-19
**Purpose**: Document technology choices, best practices, and rationale for implementation decisions

## Technology Stack Decisions

### 1. Web Framework: FastAPI

**Decision**: Use FastAPI as the async ASGI web framework

**Rationale**:
- Native async/await support aligns with Principle II (Async-First Architecture)
- Automatic OpenAPI documentation generation
- Built-in data validation via Pydantic v2
- Excellent performance characteristics for API workloads
- OAuth2PasswordBearer built-in support
- Dependency injection system via `Depends()`
- Strong typing support with Python 3.10+ type hints

**Alternatives Considered**:
- **Django REST Framework**: Mature but primarily synchronous, async support less mature
- **Flask**: Lightweight but requires more manual configuration for async, validation, and documentation
- **Starlette**: Lower-level than FastAPI, requires more boilerplate

**Best Practices**:
- Use APIRouter for modular endpoint organization
- Implement version-specific routers (api/v1/)
- Leverage dependency injection for database sessions and authentication
- Use response_model to ensure password hashes never leak in responses

### 2. ORM: SQLModel with AsyncSession

**Decision**: Use SQLModel for dual-purpose ORM and Pydantic schema models with async database operations

**Rationale**:
- Satisfies Principle III (SQLModel Dual-Purpose Models)
- Single source of truth for database models and API schemas
- Built on top of SQLAlchemy ORM and Pydantic v2
- Native async support via `sqlmodel.ext.asyncio.session.AsyncSession`
- Reduces code duplication between ORM models and validation schemas
- Type-safe queries and models

**Alternatives Considered**:
- **SQLAlchemy + Pydantic separately**: More boilerplate, duplicate field definitions
- **Tortoise ORM**: Async-native but smaller ecosystem, different patterns
- **Encode Databases**: Lower-level, requires raw SQL or query builders

**Best Practices**:
- Separate models: UserBase (shared), UserCreate (input), UserUpdate (partial), User (table=True)
- Use `Field(index=True)` for indexed columns (email)
- Use `Field(unique=True)` for uniqueness constraints
- Define `created_at` and `updated_at` with defaults for automatic timestamps

### 3. Database: PostgreSQL (Production), SQLite (Testing)

**Decision**: PostgreSQL for production, SQLite for test isolation

**Rationale**:
- PostgreSQL provides production-grade reliability, ACID compliance, and performance
- SQLite enables fast, isolated test execution without external dependencies
- Both supported by SQLModel/SQLAlchemy
- PostgreSQL supports UUID primary keys natively
- Connection pooling via asyncpg driver

**Alternatives Considered**:
- **MySQL/MariaDB**: Capable but PostgreSQL has better async driver support (asyncpg)
- **Test containers for PostgreSQL**: Slower test execution, requires Docker in CI/CD

**Best Practices**:
- Use asyncpg driver for PostgreSQL (high performance async driver)
- Configure connection pool size: min 5, max 20 connections
- Use SQLite `:memory:` databases for unit tests
- Separate test database configuration in conftest.py

### 4. Migrations: Alembic

**Decision**: Use Alembic for database schema versioning and migrations

**Rationale**:
- De facto standard for SQLAlchemy-based projects
- Supports async migrations via async engine
- Autogenerate migrations from model changes
- Rollback capabilities for safe deployments
- Version control for database schema

**Alternatives Considered**:
- **Manual SQL migrations**: Error-prone, no autogeneration
- **Django migrations**: Tied to Django framework

**Best Practices**:
- Configure `env.py` for async operations
- Use autogenerate but always review migrations manually
- Include migration version in deployment process
- Test migrations with both upgrade and downgrade paths

### 5. Authentication: OAuth2 Password Flow + JWT

**Decision**: OAuth2PasswordBearer with JWT access tokens (1-hour expiration)

**Rationale**:
- OAuth2 is industry-standard authentication protocol
- JWT tokens are stateless, no server-side session storage required
- 1-hour expiration balances security (short-lived tokens) with UX (reasonable session length)
- python-jose library provides robust JWT implementation
- FastAPI built-in OAuth2PasswordBearer simplifies integration

**Alternatives Considered**:
- **Session-based auth**: Requires session storage (Redis/database), stateful
- **OAuth2 with refresh tokens**: Added complexity, out of scope for MVP
- **API keys**: Less secure, no expiration, no user context

**Best Practices**:
- Use HS256 algorithm for JWT signing
- Store SECRET_KEY in environment variables, generate with `openssl rand -hex 32`
- Include user ID and expiration in JWT payload
- Validate token expiration on every protected endpoint
- Return 401 Unauthorized for invalid/expired tokens

### 6. Password Security: bcrypt + Weak Password Validation

**Decision**: bcrypt for hashing, zxcvbn or custom weak password list for validation

**Rationale**:
- bcrypt is industry-standard, computationally expensive to brute force
- Adjustable work factor (cost parameter) for future-proofing
- passlib library provides clean bcrypt interface
- Weak password validation prevents common passwords from breach databases (e.g., "password123", "12345678")
- Modern security guidance prioritizes blocking known-weak passwords over arbitrary complexity rules

**Alternatives Considered**:
- **argon2**: More modern but bcrypt is battle-tested and widely adopted
- **PBKDF2**: Less resistant to GPU-based attacks than bcrypt
- **Complexity rules (special chars, etc.)**: Frustrates users, doesn't prevent weak passwords

**Best Practices**:
- Use passlib's CryptContext with bcrypt scheme
- Set bcrypt rounds to 12 (balance security and performance)
- Never log passwords or password hashes
- Maintain list of top 10,000 most common passwords for rejection
- Consider zxcvbn library for advanced password strength estimation

### 7. Configuration Management: Pydantic Settings + python-dotenv

**Decision**: Pydantic Settings for typed configuration with python-dotenv for .env file loading

**Rationale**:
- Type-safe configuration with validation
- Automatic environment variable parsing
- Support for .env files in development
- Integrates seamlessly with FastAPI/Pydantic ecosystem
- Validation errors at startup if required config missing

**Alternatives Considered**:
- **os.environ directly**: No type safety or validation
- **python-decouple**: Less feature-rich than Pydantic Settings
- **config files (YAML/JSON)**: Environment variables are more secure for secrets

**Best Practices**:
- Define BaseSettings class with all configuration
- Use `Field(...)` for required variables (error if missing)
- Provide defaults for non-sensitive settings
- Never commit .env files to version control
- Include .env.example with placeholder values

### 8. Logging: Python logging + structlog (optional)

**Decision**: Python standard logging with structured output format

**Rationale**:
- Standard library, no additional dependencies
- Configurable log levels and handlers
- Integration with FastAPI middleware
- Requirement: Log all auth events (login success/failure, registration) and errors

**Alternatives Considered**:
- **structlog**: Better structured logging but adds dependency
- **loguru**: Modern interface but non-standard

**Best Practices**:
- Log levels: DEBUG (dev), INFO (auth events), WARNING (validation failures), ERROR (exceptions)
- Include timestamp, log level, user context (if available)
- Never log sensitive data: passwords, tokens, password hashes
- Log format: JSON for production (machine-readable), human-readable for development
- Log failed login attempts with attempted email (not password) and failure reason
- Log successful logins with user ID and timestamp
- Log all user registrations with user ID and timestamp

### 9. Testing: pytest + pytest-asyncio + HTTPX AsyncClient

**Decision**: pytest for test framework, pytest-asyncio for async tests, HTTPX AsyncClient for HTTP testing

**Rationale**:
- pytest is Python standard for testing
- pytest-asyncio enables async test functions
- HTTPX AsyncClient matches FastAPI's async patterns
- Fast test execution with in-memory SQLite
- Comprehensive fixture support via conftest.py

**Alternatives Considered**:
- **unittest**: Less feature-rich, more boilerplate
- **Requests library**: Synchronous only, doesn't match async API

**Best Practices**:
- Use conftest.py for shared fixtures (test database, AsyncClient, test user)
- Create fresh test database for each test function (isolation)
- Use `pytest.mark.asyncio` for async test functions
- Test both success and failure scenarios
- Test edge cases: duplicate emails, weak passwords, expired tokens, invalid tokens

### 10. Dependency Management: Poetry

**Decision**: Poetry for dependency management and packaging

**Rationale**:
- Modern Python dependency management
- Deterministic builds via lock file
- Virtual environment management
- Development vs production dependencies separation
- Better dependency resolution than pip

**Alternatives Considered**:
- **pip + requirements.txt**: No lock file, less deterministic
- **pipenv**: Slower, less actively maintained

**Best Practices**:
- Separate dev dependencies (pytest, black, mypy) from production
- Pin major versions, allow minor/patch updates
- Regularly update dependencies for security patches
- Use `poetry export` to generate requirements.txt if needed

## Security Decisions

### Field Length Limits

**Decision**:
- Email: 255 characters max (RFC 5321 standard)
- Full name: 100 characters max (accommodates international names)

**Rationale**: Prevents abuse while accommodating legitimate use cases

### Database Connection Pool

**Decision**: 20 connections minimum

**Rationale**: Supports 100 concurrent users with async connection reuse. Each request holds a connection briefly (typically <100ms), allowing high throughput with modest connection count.

### Token Expiration

**Decision**: 1-hour JWT expiration

**Rationale**: Balances security (limits exposure window if token compromised) with user experience (reasonable session length without frequent re-authentication)

## Integration Patterns

### Email Case Sensitivity

**Decision**: Treat emails as case-insensitive for uniqueness and login

**Rationale**: Email addresses are case-insensitive per RFC 5321. Prevents confusion when users register as "User@Example.com" and login as "user@example.com"

**Implementation**: Normalize email to lowercase before storage and comparison

### Timestamp Management

**Decision**: Automatically manage created_at and updated_at timestamps

**Rationale**: Ensures accurate audit trail without requiring manual timestamp management in business logic

**Implementation**: Use SQLModel `default` and `sa_column_kwargs={"onupdate": datetime.utcnow}` for automatic updates

### Error Responses

**Decision**: Use FastAPI HTTPException with appropriate status codes

**Rationale**: Standard HTTP semantics for API consumers

**Status Codes**:
- 200 OK: Successful GET/PATCH
- 201 Created: Successful POST (registration)
- 400 Bad Request: Validation errors (weak password, invalid email, duplicate email)
- 401 Unauthorized: Invalid/missing/expired token
- 422 Unprocessable Entity: Pydantic validation errors

## Performance Considerations

### Connection Pooling

**Configuration**:
```python
pool_size=20  # Min connections
max_overflow=10  # Additional connections under load
pool_timeout=30  # Wait for available connection (seconds)
pool_recycle=3600  # Recycle connections after 1 hour
```

### Database Indexes

**Required Indexes**:
- `email` column: Unique index for fast lookup during login and duplicate checking
- `created_at` column: Index if user listing by registration date is added later

### Query Optimization

- Use `select()` with explicit columns instead of loading all fields when not needed
- Avoid N+1 queries (not applicable for single-entity user management)

## Deployment Considerations

### Environment Variables

**Required**:
- `DATABASE_URL`: PostgreSQL connection string (e.g., `postgresql+asyncpg://user:pass@localhost/dbname`)
- `SECRET_KEY`: JWT signing key (generate with `openssl rand -hex 32`)
- `ALGORITHM`: JWT algorithm (default: `HS256`)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration (default: `60`)

**Optional**:
- `DATABASE_POOL_SIZE`: Connection pool size (default: `20`)
- `LOG_LEVEL`: Logging level (default: `INFO`)

### Container Deployment

**Docker Considerations**:
- Use multi-stage builds for smaller images
- Run as non-root user
- Use environment variables for configuration (never bake secrets into image)
- Health check endpoint: `GET /users/open` (POST in spec but GET more standard for health checks)

## Summary

All technology choices align with the project constitution and support the feature requirements:
- Async-first architecture with FastAPI and SQLModel AsyncSession
- Type-safe with Python 3.10+ and Pydantic v2
- Secure with bcrypt, JWT, weak password validation, and comprehensive logging
- Testable with pytest-asyncio and isolated test databases
- Scalable with connection pooling supporting 100+ concurrent users
- Maintainable with clear separation of concerns and modular structure
