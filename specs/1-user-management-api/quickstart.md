# Quickstart Guide: User Management API

**Feature**: User Management API
**Date**: 2025-11-19
**Purpose**: Quick reference for testing and validating the implemented API

## Prerequisites

- API running locally at `http://localhost:8000`
- PostgreSQL database initialized with migrations
- Environment variables configured (.env file)

## Test Scenarios

### Scenario 1: Health Check (No Authentication Required)

**Purpose**: Verify API is running and responding

**Request**:
```bash
curl -X POST http://localhost:8000/users/open
```

**Expected Response** (200 OK):
```json
{
  "status": "ok",
  "message": "API is available"
}
```

**Success Criteria**:
- Response time < 100ms
- Status code 200
- No authentication required

---

### Scenario 2: User Registration (Happy Path)

**Purpose**: Create a new user account with valid credentials

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

**Expected Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "john.doe@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-11-19T10:30:00Z",
  "updated_at": "2025-11-19T10:30:00Z"
}
```

**Success Criteria**:
- Status code 201
- User created in database
- Password is hashed (not returned)
- `is_active=true`, `is_superuser=false`
- `created_at` and `updated_at` timestamps present
- Response time < 2 seconds

**Validation**: User can now log in with these credentials

---

### Scenario 3: Registration with Invalid Email

**Purpose**: Verify email format validation

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "notanemail",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

**Expected Response** (400 Bad Request or 422 Unprocessable Entity):
```json
{
  "detail": "Invalid email format"
}
```

**Success Criteria**:
- Status code 400 or 422
- User not created in database
- Clear error message about email format

---

### Scenario 4: Registration with Weak Password

**Purpose**: Verify weak password rejection

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane.doe@example.com",
    "password": "password123",
    "full_name": "Jane Doe"
  }'
```

**Expected Response** (400 Bad Request):
```json
{
  "detail": "Password is too common, please choose a stronger password"
}
```

**Success Criteria**:
- Status code 400
- User not created in database
- Clear error message about weak password

**Alternative Weak Passwords to Test**:
- `12345678`
- `password`
- `qwerty123`
- `abc12345`

---

### Scenario 5: Registration with Short Password

**Purpose**: Verify minimum password length enforcement

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "short@example.com",
    "password": "short",
    "full_name": "Short Pass"
  }'
```

**Expected Response** (422 Unprocessable Entity):
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "ensure this value has at least 8 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

**Success Criteria**:
- Status code 422
- User not created
- Validation error indicates minimum length requirement

---

### Scenario 6: Duplicate Email Registration

**Purpose**: Verify email uniqueness enforcement

**Setup**: User with email `john.doe@example.com` already exists (from Scenario 2)

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "password": "DifferentPassword456",
    "full_name": "Another John"
  }'
```

**Expected Response** (400 Bad Request):
```json
{
  "detail": "Email already registered"
}
```

**Success Criteria**:
- Status code 400
- No duplicate user created
- Original user unchanged

---

### Scenario 7: Case-Insensitive Email Uniqueness

**Purpose**: Verify emails are treated as case-insensitive

**Setup**: User with email `john.doe@example.com` already exists

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "John.Doe@Example.COM",
    "password": "AnotherPassword789",
    "full_name": "John Upper"
  }'
```

**Expected Response** (400 Bad Request):
```json
{
  "detail": "Email already registered"
}
```

**Success Criteria**:
- Status code 400
- Case variation rejected as duplicate

---

### Scenario 8: User Login (Happy Path)

**Purpose**: Authenticate user and receive JWT token

**Setup**: User `john.doe@example.com` registered (from Scenario 2)

**Request**:
```bash
curl -X POST http://localhost:8000/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john.doe@example.com&password=SecurePassword123"
```

**Expected Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Success Criteria**:
- Status code 200
- JWT token returned
- Token type is "bearer"
- Response time < 1 second
- Successful login event logged

---

### Scenario 9: Login with Wrong Password

**Purpose**: Verify authentication fails with incorrect password

**Request**:
```bash
curl -X POST http://localhost:8000/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john.doe@example.com&password=WrongPassword"
```

**Expected Response** (400 Bad Request):
```json
{
  "detail": "Incorrect email or password"
}
```

**Success Criteria**:
- Status code 400
- No token returned
- Failed login event logged with email and reason

---

### Scenario 10: Login with Non-Existent Email

**Purpose**: Verify authentication fails for non-existent users

**Request**:
```bash
curl -X POST http://localhost:8000/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=nonexistent@example.com&password=AnyPassword"
```

**Expected Response** (400 Bad Request):
```json
{
  "detail": "Incorrect email or password"
}
```

**Success Criteria**:
- Status code 400
- No token returned
- Failed login event logged

**Note**: Error message is intentionally vague to avoid user enumeration attacks

---

### Scenario 11: Get Current User Profile

**Purpose**: Retrieve authenticated user's profile

**Setup**:
1. User `john.doe@example.com` registered
2. User logged in, JWT token obtained

**Request**:
```bash
TOKEN="<jwt_token_from_login>"
curl -X GET http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "john.doe@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-11-19T10:30:00Z",
  "updated_at": "2025-11-19T10:30:00Z"
}
```

**Success Criteria**:
- Status code 200
- User profile returned
- `password_hash` NOT included in response
- Response time < 1 second

---

### Scenario 12: Get Profile Without Authentication

**Purpose**: Verify protected endpoint rejects unauthenticated requests

**Request**:
```bash
curl -X GET http://localhost:8000/users/me
```

**Expected Response** (401 Unauthorized):
```json
{
  "detail": "Not authenticated"
}
```

**Success Criteria**:
- Status code 401
- No user data returned

---

### Scenario 13: Get Profile with Invalid Token

**Purpose**: Verify protected endpoint rejects invalid tokens

**Request**:
```bash
curl -X GET http://localhost:8000/users/me \
  -H "Authorization: Bearer invalid_token_here"
```

**Expected Response** (401 Unauthorized):
```json
{
  "detail": "Could not validate credentials"
}
```

**Success Criteria**:
- Status code 401
- No user data returned

---

### Scenario 14: Update User Profile

**Purpose**: Update authenticated user's full name

**Setup**:
1. User `john.doe@example.com` registered and logged in
2. JWT token obtained

**Request**:
```bash
TOKEN="<jwt_token_from_login>"
curl -X PATCH http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Jonathan Doe"
  }'
```

**Expected Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "john.doe@example.com",
  "full_name": "Jonathan Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-11-19T10:30:00Z",
  "updated_at": "2025-11-19T10:35:00Z"
}
```

**Success Criteria**:
- Status code 200
- `full_name` updated to "Jonathan Doe"
- `updated_at` timestamp changed
- `created_at` timestamp unchanged
- Response time < 1 second

**Validation**: Subsequent GET /users/me shows updated name

---

### Scenario 15: Update Profile with Empty Name

**Purpose**: Verify validation rejects empty full_name

**Setup**: User logged in with JWT token

**Request**:
```bash
TOKEN="<jwt_token_from_login>"
curl -X PATCH http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": ""
  }'
```

**Expected Response** (400 Bad Request or 422 Unprocessable Entity):
```json
{
  "detail": "Full name cannot be empty"
}
```

**Success Criteria**:
- Status code 400 or 422
- Profile not updated
- Original full_name unchanged

---

### Scenario 16: Concurrent User Registrations

**Purpose**: Verify system handles 100 concurrent registrations without errors

**Setup**: Automated test script creating 100 users simultaneously

**Approach**:
```bash
# Using GNU Parallel or similar tool
seq 1 100 | parallel -j 100 curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json" \
  -d '{"email": "user{}@example.com", "password": "SecurePass{}", "full_name": "User {}"}'
```

**Expected Results**:
- All 100 requests complete successfully
- 100 unique users created in database
- No database deadlocks or connection pool exhaustion
- Average response time < 2 seconds

**Success Criteria** (from spec SC-007):
- System handles 100 concurrent registrations without errors

---

### Scenario 17: Token Expiration

**Purpose**: Verify expired tokens are rejected

**Setup**:
1. User logged in and JWT token obtained
2. Wait 1 hour + 1 minute (or set ACCESS_TOKEN_EXPIRE_MINUTES=1 for testing)

**Request**:
```bash
EXPIRED_TOKEN="<jwt_token_from_1_hour_ago>"
curl -X GET http://localhost:8000/users/me \
  -H "Authorization: Bearer $EXPIRED_TOKEN"
```

**Expected Response** (401 Unauthorized):
```json
{
  "detail": "Token expired"
}
```

**Success Criteria**:
- Status code 401
- Clear error about token expiration
- User must re-authenticate to continue

---

### Scenario 18: Unicode Support in Full Name

**Purpose**: Verify system correctly handles international characters

**Request**:
```bash
curl -X POST http://localhost:8000/users/signup \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{
    "email": "jose@example.com",
    "password": "SecurePassword123",
    "full_name": "José García"
  }'
```

**Expected Response** (201 Created):
```json
{
  "id": "...",
  "email": "jose@example.com",
  "full_name": "José García",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-11-19T10:30:00Z",
  "updated_at": "2025-11-19T10:30:00Z"
}
```

**Success Criteria**:
- Unicode characters stored and retrieved correctly
- No character encoding issues

**Additional Unicode Tests**:
- Chinese: "李明"
- Cyrillic: "Владимир"
- Arabic: "محمد"
- Emoji (if supported): "John 👨‍💻 Doe"

---

## Quick Validation Checklist

After implementation, verify all scenarios pass:

- [ ] Health check responds in <100ms
- [ ] User registration with valid data succeeds (201)
- [ ] Invalid email format rejected (400/422)
- [ ] Weak passwords rejected (400)
- [ ] Short passwords rejected (422)
- [ ] Duplicate emails rejected (400)
- [ ] Case-insensitive email uniqueness enforced
- [ ] Login with correct credentials succeeds (200)
- [ ] Login with wrong password fails (400)
- [ ] Login with non-existent email fails (400)
- [ ] Get profile with valid token succeeds (200)
- [ ] Get profile without token fails (401)
- [ ] Get profile with invalid token fails (401)
- [ ] Update profile with valid data succeeds (200)
- [ ] Update profile with empty name fails (400/422)
- [ ] 100 concurrent registrations succeed
- [ ] Expired tokens rejected (401)
- [ ] Unicode names supported
- [ ] password_hash never appears in any response
- [ ] All auth events and errors logged

---

## Logging Verification

Check logs for the following events:

**Successful Registration** (Scenario 2):
```
INFO: User registration: user_id=550e8400-e29b-41d4-a716-446655440000, email=john.doe@example.com, timestamp=2025-11-19T10:30:00Z
```

**Failed Login** (Scenario 9):
```
WARNING: Failed login attempt: email=john.doe@example.com, reason=incorrect_password, timestamp=2025-11-19T10:35:00Z
```

**Successful Login** (Scenario 8):
```
INFO: Successful login: user_id=550e8400-e29b-41d4-a716-446655440000, timestamp=2025-11-19T10:36:00Z
```

**Application Error**:
```
ERROR: [error_type]: [error_context], timestamp=2025-11-19T10:40:00Z
```

**Verify**:
- No passwords or tokens appear in logs
- Timestamps are in UTC
- User IDs (not emails) used in most logs for privacy

---

## Performance Benchmarks

Use tools like Apache Bench (ab) or hey for load testing:

### Registration Performance
```bash
hey -n 1000 -c 10 -m POST -H "Content-Type: application/json" \
  -d '{"email":"load@example.com","password":"LoadTest123","full_name":"Load Test"}' \
  http://localhost:8000/users/signup
```

**Target**: Average response time < 2 seconds

### Authentication Performance
```bash
hey -n 1000 -c 10 -m POST -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john.doe@example.com&password=SecurePassword123" \
  http://localhost:8000/login/access-token
```

**Target**: Average response time < 1 second

### Health Check Performance
```bash
hey -n 10000 -c 50 -m POST http://localhost:8000/users/open
```

**Target**: Average response time < 100ms

---

## Database Verification

Connect to PostgreSQL and verify data integrity:

```sql
-- Check user count
SELECT COUNT(*) FROM users;

-- Verify password hashes (all should be bcrypt hashes starting with $2b$)
SELECT id, email, LEFT(password_hash, 10) FROM users LIMIT 5;

-- Verify email uniqueness (should return 0 duplicates)
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;

-- Verify timestamps (updated_at >= created_at)
SELECT id, email, created_at, updated_at FROM users
WHERE updated_at < created_at;

-- Check indexes
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'users';
```

**Expected**:
- All password_hash values start with `$2b$12$` (bcrypt with 12 rounds)
- No duplicate emails
- All updated_at >= created_at
- Unique index on email exists

---

## Next Steps

After validating all scenarios:
1. Run full test suite: `pytest`
2. Check test coverage: `pytest --cov=app`
3. Review logs for any unexpected errors
4. Proceed to production deployment
