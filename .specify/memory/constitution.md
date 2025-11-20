<!--
  SYNC IMPACT REPORT

  Version change: [INITIAL] → 1.0.0

  Modified principles: N/A (initial version)

  Added sections:
    - Core Principles (I-VII)
    - Technology Stack
    - Development Workflow
    - Governance

  Removed sections: N/A

  Templates requiring updates:
    ✅ plan-template.md - Constitution Check section aligns with principles
    ✅ spec-template.md - No changes needed (technology-agnostic design maintained)
    ✅ tasks-template.md - Task format supports async patterns and modular structure

  Follow-up TODOs: None
-->

# User Management API Backend Constitution

## Core Principles

### I. Modern Python Type Safety

All code MUST use Python 3.10+ type hints with modern union syntax (`str | None`
instead of `Optional[str]`). Every function signature, class attribute, and
variable annotation must be fully typed. No use of `Any` type unless absolutely
necessary and explicitly justified.

**Rationale**: Type safety catches errors at development time, improves IDE
support, and serves as executable documentation. Modern syntax improves
readability and aligns with Python's evolution.

### II. Async-First Architecture

All I/O operations MUST be asynchronous. Database operations use `AsyncSession`
from `sqlmodel.ext.asyncio.session`. All API endpoints are `async def`. Blocking
operations are prohibited in the main execution path.

**Rationale**: Async architecture enables high concurrency and efficient
resource utilization for API workloads. Consistent async usage prevents
accidental blocking that degrades performance.

### III. SQLModel Dual-Purpose Models

All data models MUST use SQLModel for both database tables and Pydantic schemas.
Models are organized as: `EntityBase` (shared fields), `EntityCreate` (input),
`EntityUpdate` (partial updates), and `Entity` (table=True, full model).
Pydantic v2 `model_config = ConfigDict(...)` is used for configuration.

**Rationale**: SQLModel eliminates duplication between ORM models and API
schemas, reducing maintenance burden and ensuring schema consistency. The
separation pattern provides clear boundaries for input validation and
output serialization.

### IV. Security by Default

Sensitive data MUST NEVER appear in API responses. Use FastAPI `response_model`
to explicitly filter outputs. Passwords are hashed using `passlib[bcrypt]`.
Authentication uses OAuth2PasswordBearer with `python-jose` for JWT tokens.
All endpoints validate permissions via dependency injection.

**Rationale**: Defense in depth prevents credential leakage. Explicit response
models make security guarantees visible in code. Dependency injection centralizes
auth logic and makes it auditable.

### V. Dependency Injection for Infrastructure

Database sessions, authentication state, and configuration MUST be injected via
FastAPI `Depends`. No global state or direct instantiation of infrastructure
components in business logic. All dependencies are testable.

**Rationale**: Dependency injection enables testing with mocks, makes
dependencies explicit, and supports multiple configurations (dev, test, prod)
without code changes.

### VI. Modular Project Structure

Code organization follows:
- `app/api/v1/endpoints` - API route handlers
- `app/core` - Configuration, security, dependencies
- `app/models` - SQLModel definitions
- `app/db` - Database session and engine setup
- `app/schemas` - Complex response/request schemas (when models insufficient)

**Rationale**: Clear separation of concerns improves navigability, enables
parallel development, and makes the codebase predictable for new contributors.
Versioned API structure (`v1/`) prepares for future non-breaking evolution.

### VII. Testing with Async Isolation

Tests use `pytest` with `pytest-asyncio`. Database tests run against a test
database container or in-memory SQLite, initialized via `conftest.py`. HTTP
tests use HTTPX `AsyncClient`. Each test is isolated with independent fixtures.

**Rationale**: Test isolation prevents flaky tests. Async test clients match
production async patterns. Containerized or in-memory databases enable fast,
repeatable CI/CD pipelines.

## Technology Stack

**Language**: Python 3.10+

**Core Dependencies**:
- **Framework**: FastAPI (async ASGI)
- **ORM**: SQLModel (with AsyncSession support)
- **Database**: PostgreSQL (production), SQLite (testing)
- **Authentication**: OAuth2PasswordBearer, python-jose[cryptography],
  passlib[bcrypt]
- **Configuration**: Pydantic Settings, python-dotenv
- **Migrations**: Alembic

**Development Tools**:
- **Dependency Manager**: Poetry
- **Testing**: pytest, pytest-asyncio, HTTPX (AsyncClient)
- **Linting/Formatting**: Ruff (or Black + isort + Flake8)

**Deployment**:
- ASGI server: Uvicorn or Hypercorn
- Containerization: Docker (optional)

## Development Workflow

### Feature Implementation

1. **Specification First**: Use `/speckit.specify` to create technology-agnostic
   user stories and requirements
2. **Technical Planning**: Use `/speckit.plan` to design data models, API
   contracts, and architecture aligned with these constitution principles
3. **Task Breakdown**: Use `/speckit.tasks` to generate implementation tasks
   organized by user story
4. **Test-Driven (Optional)**: If tests specified in feature, write failing
   tests before implementation
5. **Implementation**: Complete tasks in dependency order, maintaining async
   patterns and type safety
6. **Migration Management**: Use Alembic to version database schema changes

### Code Review Gates

All code changes must:
- Pass type checking (mypy or pyright)
- Pass linting (Ruff or equivalent)
- Maintain 100% type annotation coverage
- Use async patterns consistently
- Include response_model on all endpoints returning sensitive data
- Follow the modular structure defined in Principle VI

### Complexity Justification

If a feature requires:
- More than 3 nested dependency layers
- Global state beyond application configuration
- Synchronous blocking operations in the request path
- Custom authentication beyond OAuth2PasswordBearer

Then the feature MUST document in `plan.md` Complexity Tracking section:
- Why the complexity is necessary
- What simpler alternatives were considered
- Why those alternatives are insufficient

## Governance

This constitution supersedes all other coding guidelines and practices. Any code
not in compliance must be refactored or explicitly justified in the feature's
`plan.md` Complexity Tracking section.

**Amendment Process**:
1. Amendments require documentation of rationale and impact
2. Version bump follows semantic versioning:
   - MAJOR: Backward-incompatible principle removal/redefinition
   - MINOR: New principle or material guidance expansion
   - PATCH: Clarifications, wording fixes
3. All dependent templates (plan, spec, tasks) must be updated to reflect changes

**Compliance Review**:
- All pull requests must reference this constitution
- `/speckit.plan` command enforces Constitution Check before research phase
- Constitution Check re-runs after Phase 1 design artifacts generated
- Violations documented in plan.md must be resolved or justified

**Runtime Guidance**:
- CLAUDE.md provides operational guidance for Claude Code
- Agent-specific context files updated via `update-agent-context.ps1`
- Constitution principles take precedence over agent suggestions

**Version**: 1.0.0 | **Ratified**: 2025-11-19 | **Last Amended**: 2025-11-19
