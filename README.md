# User Management API

A production-ready User Management API built with FastAPI, featuring OAuth2 authentication, user registration, and profile management.

## Features

- **User Registration** - Create accounts with email, password, and full name validation
- **OAuth2 Authentication** - Secure login with JWT tokens (1-hour expiration)
- **Profile Management** - View and update user profiles
- **Health Check** - Monitoring endpoint for uptime checks
- **Async Architecture** - High-performance async/await throughout
- **Type Safety** - Full Python 3.10+ type hints
- **Database Migrations** - Alembic-managed schema versioning
- **Comprehensive Logging** - Security event tracking

## Tech Stack

- **Python** 3.10+
- **FastAPI** - Modern async web framework
- **SQLModel** - ORM with Pydantic integration
- **PostgreSQL** - Production database (asyncpg driver)
- **Alembic** - Database migrations
- **JWT** - Token-based authentication
- **bcrypt** - Password hashing (12 rounds)
- **pytest** - Testing framework

## Quick Start

### Prerequisites

- Python 3.10 or higher
- PostgreSQL 12+ (or SQLite for development)
- Poetry (recommended) or pip

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd um-python-api
   ```

2. **Install dependencies**

   Using Poetry (recommended):
   ```bash
   poetry install
   poetry shell
   ```

   Using pip:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   - `DATABASE_URL` - Your PostgreSQL connection string
   - `SECRET_KEY` - Generate with `openssl rand -hex 32`
   - Other optional settings (see `.env.example` for details)

4. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

5. **Start the API server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, access the interactive documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Public Endpoints (No Authentication)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/signup` | Register a new user account |
| POST | `/login/access-token` | Login and receive JWT token |
| POST | `/users/open` | Health check endpoint |

### Protected Endpoints (Requires JWT Token)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get current user profile |
| PATCH | `/users/me` | Update current user profile |

## Usage Examples

### 1. Register a New User

```bash
curl -X POST "http://localhost:8000/users/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2025-11-19T10:00:00Z",
  "updated_at": "2025-11-19T10:00:00Z"
}
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/login/access-token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePassword123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Get Profile (Authenticated)

```bash
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer <your-access-token>"
```

### 4. Update Profile (Authenticated)

```bash
curl -X PATCH "http://localhost:8000/users/me" \
  -H "Authorization: Bearer <your-access-token>" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Jane Smith"}'
```

### 5. Health Check

```bash
curl -X POST "http://localhost:8000/users/open"
```

Response:
```json
{
  "status": "ok",
  "message": "API is available"
}
```

## Database Migrations

### Create a New Migration

After modifying SQLModel models:

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1  # Rollback one version
alembic downgrade <revision>  # Rollback to specific version
```

### View Migration History

```bash
alembic history
alembic current
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_users.py

# Run with verbose output
pytest -v
```

## Development

### Project Structure

```
um-python-api/
├── app/
│   ├── api/v1/
│   │   ├── endpoints/
│   │   │   ├── auth.py      # Authentication endpoints
│   │   │   └── users.py     # User management endpoints
│   │   └── router.py        # API v1 router aggregation
│   ├── core/
│   │   ├── config.py        # Pydantic Settings configuration
│   │   ├── deps.py          # Dependency injection
│   │   └── security.py      # Password hashing, JWT tokens
│   ├── db/
│   │   └── session.py       # Database session management
│   ├── models/
│   │   └── user.py          # User SQLModel models
│   ├── schemas/
│   │   └── token.py         # Token response schemas
│   └── main.py              # FastAPI application entry point
├── alembic/
│   ├── versions/            # Database migrations
│   └── env.py               # Alembic configuration
├── tests/
│   ├── conftest.py          # Test fixtures
│   ├── test_auth.py         # Authentication tests
│   └── test_users.py        # User management tests
├── .env.example             # Example environment configuration
├── alembic.ini              # Alembic configuration
├── pyproject.toml           # Poetry dependencies
└── README.md                # This file
```

### Code Quality

Type checking with mypy:
```bash
mypy app
```

Linting with ruff:
```bash
ruff check app
```

Formatting with black:
```bash
black app tests
```

## Security

### Password Requirements

- Minimum 8 characters
- Not in list of 100+ common weak passwords
- Hashed with bcrypt (12 rounds) before storage
- Never stored or logged in plaintext

### JWT Tokens

- 1-hour expiration (configurable)
- HS256 algorithm
- Includes user ID in payload
- Validated on every protected endpoint

### Email Validation

- RFC 5322 format validation
- Maximum 255 characters
- Case-insensitive uniqueness
- Normalized to lowercase

### Security Logging

All security events are logged:
- User registration (success/failure)
- Login attempts (success/failure)
- Profile updates
- Authentication errors

## Configuration

All configuration is managed through environment variables. See `.env.example` for available options.

### Required Variables

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key (generate securely!)

### Optional Variables

- `ACCESS_TOKEN_EXPIRE_MINUTES` - JWT expiration (default: 60)
- `DATABASE_POOL_SIZE` - Connection pool size (default: 20)
- `DATABASE_MAX_OVERFLOW` - Additional connections (default: 10)
- `LOG_LEVEL` - Logging verbosity (default: INFO)

## Deployment

### Production Checklist

- [ ] Generate secure `SECRET_KEY` with `openssl rand -hex 32`
- [ ] Set `DATABASE_URL` to production PostgreSQL instance
- [ ] Configure `ACCESS_TOKEN_EXPIRE_MINUTES` (consider shorter for higher security)
- [ ] Set `LOG_LEVEL=WARNING` or `LOG_LEVEL=ERROR`
- [ ] Run database migrations: `alembic upgrade head`
- [ ] Configure CORS origins in `app/main.py` (remove wildcard)
- [ ] Set up SSL/TLS for HTTPS
- [ ] Configure rate limiting
- [ ] Set up monitoring for `/users/open` health check
- [ ] Review and adjust database pool settings

### Running in Production

Using uvicorn with multiple workers:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Using gunicorn with uvicorn workers:

```bash
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install Poetry
RUN pip install poetry

# Copy dependency files
COPY pyproject.toml poetry.lock ./

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction --no-ansi

# Copy application code
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./

# Run migrations and start server
CMD alembic upgrade head && \
    uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Build and run:
```bash
docker build -t user-management-api .
docker run -p 8000:8000 --env-file .env user-management-api
```

## Troubleshooting

### Database Connection Errors

```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution**: Verify `DATABASE_URL` in `.env` is correct and PostgreSQL is running.

### Migration Errors

```
alembic.util.exc.CommandError: Can't locate revision identified by 'xyz'
```

**Solution**: Reset migrations or manually fix version history.

### Import Errors

```
ModuleNotFoundError: No module named 'app'
```

**Solution**: Ensure you're in the project root and virtual environment is activated.

### Token Expired Errors

```
{"detail": "Token expired"}
```

**Solution**: Login again to get a new token. Tokens expire after 1 hour by default.

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Run tests: `pytest`
5. Commit changes: `git commit -m "Description"`
6. Push to branch: `git push origin feature-name`
7. Create a Pull Request

## License

[Your License Here]

## Support

For issues and questions:
- Create an issue in the GitHub repository
- Contact: support@example.com
