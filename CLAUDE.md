# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **user management Python API** repository that uses **SpecKit** - a specification-driven development workflow. The repository is currently in its initial state with no application code yet, but has a complete feature development workflow configured.

## SpecKit Workflow

This project follows a structured feature development process using slash commands:

### Feature Development Lifecycle

1. **Specify** (`/speckit.specify <feature description>`)
   - Creates a feature branch with format: `###-feature-name`
   - Generates `specs/###-feature-name/spec.md` with user stories, requirements, and success criteria
   - User stories are prioritized (P1, P2, P3) and independently testable
   - Validates specification quality before proceeding
   - May ask up to 3 clarification questions for critical decisions

2. **Clarify** (`/speckit.clarify`) - *Optional*
   - Identifies underspecified areas in the spec
   - Asks targeted questions to resolve ambiguities
   - Updates spec with clarified requirements

3. **Plan** (`/speckit.plan`)
   - Creates technical implementation plan in `specs/###-feature-name/plan.md`
   - Generates design artifacts:
     - `research.md` - Technology decisions and rationale
     - `data-model.md` - Entity definitions and relationships
     - `contracts/` - API contracts (OpenAPI/GraphQL schemas)
     - `quickstart.md` - Test scenarios
   - Validates against project constitution
   - Updates Claude Code context automatically

4. **Tasks** (`/speckit.tasks`)
   - Generates `specs/###-feature-name/tasks.md`
   - Tasks organized by user story (Phase 1: Setup, Phase 2: Foundational, Phase 3+: User Stories, Final: Polish)
   - Each task includes:
     - Checkbox format: `- [ ] T### [P] [US#] Description with file path`
     - Task ID (T001, T002, etc.)
     - `[P]` marker for parallelizable tasks
     - `[US#]` label for user story mapping
   - Includes dependency graph and parallel execution opportunities

5. **Implement** (`/speckit.implement`)
   - Executes tasks from `tasks.md` in dependency order
   - Processes each phase sequentially
   - Marks tasks complete as they're finished

6. **Analyze** (`/speckit.analyze`)
   - Performs consistency check across spec.md, plan.md, and tasks.md
   - Identifies gaps and inconsistencies
   - Non-destructive analysis

### Utility Commands

- `/speckit.constitution` - Create/update project principles and constraints
- `/speckit.checklist` - Generate custom checklists for features
- `/speckit.taskstoissues` - Convert tasks to GitHub issues

## Key Conventions

### Specification Requirements

- **Technology-agnostic**: Specifications focus on WHAT and WHY, not HOW
- **User-focused**: Written for business stakeholders, not developers
- **Testable requirements**: Every requirement must be verifiable
- **Success criteria**: Must be measurable and technology-agnostic
  - Good: "Users can complete checkout in under 3 minutes"
  - Bad: "API response time is under 200ms" (too technical)

### Task Format Rules

All tasks MUST follow this exact format:
```
- [ ] T### [P] [US#] Description with file path
```

Components:
- `- [ ]` - Markdown checkbox (required)
- `T###` - Sequential task ID (required)
- `[P]` - Parallel marker (optional, for independent tasks)
- `[US#]` - User story label (required for story phases: US1, US2, etc.)
- Description with exact file path (required)

### Branch Naming

Feature branches follow: `###-short-name` where:
- `###` is an auto-incremented feature number
- `short-name` is a 2-4 word description (e.g., "user-auth", "oauth2-api-integration")

## Directory Structure

```
.claude/
  commands/           # SpecKit slash commands
.specify/
  memory/
    constitution.md   # Project principles (template, not yet configured)
  scripts/
    powershell/       # Workflow automation scripts
  templates/          # Templates for spec, plan, tasks, checklists
specs/                # Created per feature (not yet exists)
  ###-feature-name/
    spec.md           # Feature specification
    plan.md           # Technical implementation plan
    tasks.md          # Implementation tasks
    research.md       # Technology decisions
    data-model.md     # Entity definitions
    contracts/        # API contracts
    quickstart.md     # Test scenarios
    checklists/       # Quality validation checklists
```

## PowerShell Scripts

Key automation scripts in `.specify/scripts/powershell/`:

- `create-new-feature.ps1 -Json "$ARGUMENTS"` - Initialize new feature branch and spec
- `setup-plan.ps1 -Json` - Setup planning environment
- `check-prerequisites.ps1 -Json` - Validate prerequisites for task generation
- `update-agent-context.ps1 -AgentType claude` - Update Claude Code context

All scripts support `-Json` flag for machine-readable output.

## Working with This Repository

### Starting a New Feature

1. Use `/speckit.specify <description>` to begin
2. Answer any clarification questions
3. Review generated spec, then run `/speckit.plan`
4. Generate tasks with `/speckit.tasks`
5. Implement with `/speckit.implement` or manually complete tasks

### Reading Workflow State

- Check current branch to identify active feature
- Read `specs/###-feature-name/` to understand feature context
- Check `tasks.md` for implementation progress

### Path Handling

- Always use absolute paths when working with workflow scripts
- Scripts parse and return JSON with absolute paths for key files
- For single quotes in arguments: use escape syntax `'I'\''m Groot'` or double-quotes `"I'm Groot"`

## Project Constitution

The repository follows a formal constitution at `.specify/memory/constitution.md` (v1.0.0) that defines:

**Core Principles**:
1. Modern Python Type Safety (3.10+ syntax, full annotations)
2. Async-First Architecture (AsyncSession, async endpoints)
3. SQLModel Dual-Purpose Models (Base/Create/Update/Entity pattern)
4. Security by Default (response_model filtering, hashed passwords)
5. Dependency Injection (FastAPI Depends for all infrastructure)
6. Modular Project Structure (app/api/v1/endpoints, app/core, app/models, app/db)
7. Testing with Async Isolation (pytest-asyncio, AsyncClient)

**Technology Stack**:
- Python 3.10+, FastAPI, SQLModel, PostgreSQL, OAuth2 + JWT
- Poetry for dependencies, Alembic for migrations
- pytest + HTTPX for testing

**Key Rules**:
- All database operations use AsyncSession
- No `Optional[T]` - use `T | None` instead
- All endpoints must be `async def`
- Never return hashed passwords (use response_model)
- Justify complexity in plan.md if exceeding standard patterns

## Active Feature: User Management API (1-user-management-api)

**Status**: Planning complete, ready for implementation

**Feature Overview**:
- User registration with email/password validation
- OAuth2 password flow authentication with JWT tokens (1-hour expiration)
- Protected profile retrieval and updates
- Health check endpoint for monitoring
- Comprehensive security event logging

**Technical Decisions** (from specs/1-user-management-api/research.md):
- **Framework**: FastAPI with async/await
- **ORM**: SQLModel with AsyncSession (UserBase/UserCreate/UserUpdate/User pattern)
- **Database**: PostgreSQL (production), SQLite (testing) with asyncpg driver
- **Migrations**: Alembic with async support
- **Authentication**: OAuth2PasswordBearer + python-jose for JWT
- **Password Security**: passlib[bcrypt] with 12 rounds + weak password validation
- **Configuration**: Pydantic Settings + python-dotenv
- **Testing**: pytest + pytest-asyncio + HTTPX AsyncClient
- **Logging**: Python logging (INFO for auth events, WARNING for failures, ERROR for exceptions)

**Project Structure** (from specs/1-user-management-api/plan.md):
```
app/
├── main.py              # FastAPI application entry point
├── api/v1/endpoints/    # auth.py (login), users.py (registration, profile)
├── core/                # config.py, security.py, deps.py
├── models/              # user.py (SQLModel User entity)
├── db/                  # session.py (AsyncSession setup)
└── schemas/             # token.py (Token response models)
tests/
├── conftest.py          # Test fixtures (test DB, AsyncClient)
├── test_auth.py         # Authentication tests
└── test_users.py        # User registration and profile tests
```

**Key Configuration**:
- Database pool size: 20 connections minimum
- JWT token expiration: 60 minutes (ACCESS_TOKEN_EXPIRE_MINUTES)
- Email max length: 255 characters
- Full name max length: 100 characters
- Password min length: 8 characters + weak password check
- Bcrypt rounds: 12

**Implementation References**:
- Spec: specs/1-user-management-api/spec.md
- Plan: specs/1-user-management-api/plan.md
- Data Model: specs/1-user-management-api/data-model.md
- API Contract: specs/1-user-management-api/contracts/openapi.yaml
- Test Scenarios: specs/1-user-management-api/quickstart.md
- Research: specs/1-user-management-api/research.md

## Important Notes

- This repository uses SpecKit for feature-driven development
- First feature (User Management API) planning is complete
- Constitution principles have been validated (all 7 principles pass)
- Ready for `/speckit.tasks` to generate implementation tasks
- All code must follow async patterns and type safety requirements
