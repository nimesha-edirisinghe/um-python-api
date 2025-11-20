# Data Model: User Management API

**Feature**: User Management API
**Date**: 2025-11-19
**Purpose**: Define entities, fields, relationships, validation rules, and state transitions

## Entity: User

### Description
Represents a registered user account in the system. Users are created through public registration and can authenticate to access protected resources.

### Fields

| Field Name | Type | Constraints | Description |
|------------|------|-------------|-------------|
| `id` | UUID | Primary Key, Not Null | Unique identifier for the user, auto-generated |
| `email` | String(255) | Unique, Not Null, Indexed | User's email address, used for login |
| `password_hash` | String | Not Null | Bcrypt-hashed password, never exposed in API responses |
| `full_name` | String(100) | Not Null | User's full display name |
| `is_active` | Boolean | Not Null, Default: True | Whether user account is active |
| `is_superuser` | Boolean | Not Null, Default: False | Whether user has superuser privileges |
| `created_at` | DateTime (UTC) | Not Null, Auto-set on creation | Timestamp when user was created |
| `updated_at` | DateTime (UTC) | Not Null, Auto-updated on modification | Timestamp of last update |

### Validation Rules

#### Email Validation
- **Format**: Must conform to RFC 5322 email format
- **Length**: Maximum 255 characters
- **Uniqueness**: Case-insensitive unique constraint (normalize to lowercase before storage)
- **Examples**:
  - ✅ Valid: `user@example.com`, `name.surname@company.co.uk`, `user+tag@domain.com`
  - ❌ Invalid: `notanemail`, `user@`, `@domain.com`, `user space@domain.com`

#### Password Validation
- **Length**: Minimum 8 characters
- **Weak Password Check**: Must not match common passwords from breach databases
  - Reject: "password", "12345678", "password123", "qwerty", "abc123", etc.
  - Use list of top 10,000 most common compromised passwords
- **Hashing**: Bcrypt with 12 rounds before storage
- **Never stored or logged in plaintext**

#### Full Name Validation
- **Length**: Maximum 100 characters, minimum 1 character
- **Character Set**: Support Unicode (international names like "José García", "李明", "Владимир")
- **Empty String**: Not allowed (must have at least one character)

#### Boolean Fields
- `is_active`: Defaults to `true` on creation, can be set to `false` to disable account
- `is_superuser`: Defaults to `false` on creation, cannot be self-assigned by users

### SQLModel Schema Structure

Following Principle III (SQLModel Dual-Purpose Models), the User entity is split into four model classes:

#### 1. UserBase (Shared Fields)
```python
class UserBase(SQLModel):
    email: str = Field(max_length=255, index=True)
    full_name: str = Field(max_length=100)
```

#### 2. UserCreate (Input for Registration)
```python
class UserCreate(UserBase):
    password: str = Field(min_length=8)
```

**Note**: `password` is plaintext input, validated for strength, then hashed before storage.

#### 3. UserUpdate (Partial Update)
```python
class UserUpdate(SQLModel):
    full_name: str | None = Field(default=None, max_length=100)
```

**Note**: Only `full_name` is updatable by users. Other fields require admin privileges (out of scope).

#### 4. User (Database Table)
```python
class User(UserBase, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    password_hash: str = Field()
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow, sa_column_kwargs={"onupdate": datetime.utcnow})
```

### Uniqueness Constraints

#### Email Uniqueness
- **Implementation**: Database unique constraint on `email` column
- **Case Sensitivity**: Case-insensitive (normalize to lowercase before insert/query)
- **Rationale**: Prevents duplicate accounts, emails are naturally case-insensitive per RFC 5321

**Edge Case Handling**:
- User registers as `User@Example.com` → Stored as `user@example.com`
- Later attempt to register `user@example.com` → Rejected as duplicate
- Login with `USER@EXAMPLE.COM` → Matches stored `user@example.com`

### State Transitions

#### User Lifecycle States

```
[Non-existent]
    |
    | POST /users/signup (valid data)
    v
[Created - is_active=true, is_superuser=false]
    |
    | POST /login/access-token (valid credentials)
    v
[Authenticated - Has valid JWT token]
    |
    +-- GET /users/me (retrieve profile)
    |
    +-- PATCH /users/me (update profile)
    |
    | Token expires (after 1 hour)
    v
[Token Expired - Must re-authenticate]
    |
    | POST /login/access-token (re-authenticate)
    v
[Authenticated - New JWT token]
```

#### Account Status State Machine

```
[is_active=true] <-- Default on creation
    |
    | (Admin action - out of scope for MVP)
    v
[is_active=false] -- Login attempts rejected
```

**Note**: MVP does not include user deactivation flow. Future features may add admin endpoints to toggle `is_active`.

### Relationships

**Current Feature**: None (single-entity system)

**Future Considerations** (out of scope for MVP):
- User → Sessions (for refresh tokens, session management)
- User → AuditLog (for action tracking)
- User → Profile (extended profile information)
- User → Roles (RBAC beyond is_superuser flag)

### Indexes

#### Primary Index
- `id` (UUID): Primary key, auto-indexed

#### Secondary Indexes
- `email`: Unique index for fast lookup during:
  - Login (email + password authentication)
  - Duplicate checking during registration
  - Profile queries by email

**Index Strategy**:
- PostgreSQL UUID type for `id` (native support, efficient storage)
- B-tree index on `email` (supports exact match queries)

### Data Volume Estimates

**Initial Scale** (based on 100 concurrent users):
- Users per day: ~500 registrations
- Users per month: ~15,000 registrations
- Storage per user: ~500 bytes (UUID + email + password_hash + names + booleans + timestamps)
- Monthly storage growth: ~7.5 MB
- Annual storage growth: ~90 MB (negligible)

**Database Size Projections**:
- 1 year: ~180,000 users, ~90 MB
- 5 years: ~900,000 users, ~450 MB
- Indexes: ~2x data size (~900 MB total after 5 years)

**Conclusion**: Single-table design scales well for foreseeable future, no partitioning needed.

### Data Integrity Rules

#### On INSERT (User Registration)
1. Validate email format and length
2. Check email uniqueness (case-insensitive)
3. Validate password length and strength (reject weak passwords)
4. Hash password with bcrypt (12 rounds)
5. Normalize email to lowercase
6. Set `is_active=true`, `is_superuser=false`
7. Auto-generate `id` (UUID)
8. Auto-set `created_at`, `updated_at` to current UTC time

#### On UPDATE (Profile Update)
1. Validate `full_name` length and non-empty
2. Auto-update `updated_at` to current UTC time
3. **Immutable fields**: `id`, `email`, `password_hash`, `is_active`, `is_superuser`, `created_at` cannot be changed via PATCH /users/me

#### On SELECT (Profile Retrieval)
1. **Never include** `password_hash` in response
2. Use FastAPI `response_model` to enforce field filtering

### Concurrency Handling

#### Concurrent Updates (Edge Case)
**Scenario**: Two requests attempt to update same user's `full_name` simultaneously

**Behavior**: Last write wins (no optimistic locking in MVP)

**Rationale**:
- Profile updates are rare and low-conflict
- Worst case: One update overwrites another (acceptable for full_name)
- No data corruption risk (database ACID guarantees)

**Future Enhancement** (out of scope):
- Add `version` field for optimistic locking
- Return 409 Conflict if version mismatch

### Database Migrations

#### Initial Migration (alembic revision)
Creates `users` table with:
- All fields defined above
- Unique index on `email`
- UUID primary key on `id`
- Default values for `is_active`, `is_superuser`, timestamps

**Migration Script** (autogenerated by Alembic, then reviewed):
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    CONSTRAINT uq_users_email UNIQUE (email)
);

CREATE INDEX ix_users_email ON users (email);
```

### Security Considerations

#### Sensitive Fields
- `password_hash`: Never exposed in API responses, logs, or error messages
- `email`: PII, should be logged only in security events (login attempts), not in general application logs

#### SQL Injection Prevention
- SQLModel/SQLAlchemy parameterized queries (prevents SQL injection)
- No raw SQL concatenation
- Pydantic validation before database operations

#### Password Storage
- Never store passwords in plaintext
- Use bcrypt with cost factor 12
- Password hashing is one-way (cannot be decrypted)
- Password verification via `passlib.verify()`

## Summary

The User entity is a single-table design optimized for:
- Fast authentication queries (indexed email)
- Secure password storage (bcrypt hashing)
- Comprehensive validation (email format, password strength, field lengths)
- Audit trail (created_at, updated_at timestamps)
- Case-insensitive email uniqueness
- Type safety via SQLModel with Python 3.10+ type hints

All design decisions align with project constitution principles and support the feature's security, performance, and scalability requirements.
