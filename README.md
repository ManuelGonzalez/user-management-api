# User Management API

RESTful API for user management built with FastAPI, SQLAlchemy and PostgreSQL. It implements complete CRUD operations, request validation, consistent error handling, structured logging, automated tests and a Cloud Build pipeline for Google Cloud Run.

## Contents

- [Technical Decisions](#technical-decisions)
- [API Features](#api-features)
- [Run Locally](#run-locally)
- [Database Migrations](#database-migrations)
- [API Examples](#api-examples)
- [Swagger and Postman](#swagger-and-postman)
- [Tests](#tests)
- [Cloud Build and Deployment](#cloud-build-and-deployment)
- [Git Workflow](#git-workflow)

## Technical Decisions

- **FastAPI** was selected because it provides high-performance request handling, automatic OpenAPI documentation and first-class Pydantic validation.
- **PostgreSQL + SQLAlchemy** were selected for transactional user data, uniqueness constraints and portability across local and cloud environments.
- **Cloud Run** is the target deployment platform because the API is stateless and fits well in a container-based serverless runtime.
- **Apache Spark, Beam and PySpark were evaluated but not used** because this challenge is a transactional CRUD API, not a batch or streaming data-processing workload. Adding those tools would increase operational complexity without improving the solution.

## API Features

- Create, read, update and delete users.
- Unique `username` and `email` validation.
- Role validation: `admin`, `user`, `guest`.
- Pagination with `skip` and `limit`.
- Optional filters by `role` and `active`.
- Health check endpoint for deployment probes.
- Swagger/OpenAPI documentation at `/docs`.
- Versioned database migrations with Alembic.

## User Model

| Field | Type | Notes |
| --- | --- | --- |
| `id` | integer | Auto-generated identifier |
| `username` | string | Unique, 3-50 chars |
| `email` | string | Unique, valid email |
| `first_name` | string | Required |
| `last_name` | string | Required |
| `role` | enum | `admin`, `user`, `guest` |
| `created_at` | datetime | Generated on creation |
| `updated_at` | datetime | Updated on modification |
| `active` | boolean | Defaults to `true` |

## Run Locally

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

For Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Run with the default local SQLite database:

```bash
uvicorn app.main:app --reload
```

Run with PostgreSQL using Docker Compose:

```bash
docker compose up --build
```

The API will be available at:

- `http://localhost:8080`
- `http://localhost:8080/docs`
- `http://localhost:8080/health`

## Database Migrations

Alembic is included to manage schema changes in production-like environments.

Run migrations against the configured `DATABASE_URL`:

```bash
alembic upgrade head
```

Create a new migration after model changes:

```bash
alembic revision --autogenerate -m "describe change"
```

For local demos, `AUTO_CREATE_TABLES=true` allows the application to create tables on startup. For production, prefer `AUTO_CREATE_TABLES=false` and run Alembic as part of the release process.

## Environment Variables

| Variable | Description | Example |
| --- | --- | --- |
| `ENVIRONMENT` | Runtime environment name | `local` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `AUTO_CREATE_TABLES` | Creates tables on startup for local demos | `true` |
| `DATABASE_URL` | SQLAlchemy database URL | `postgresql+psycopg://postgres:postgres@localhost:5432/users` |

## API Examples

Create a user:

```bash
curl -X POST http://localhost:8080/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "manuel.gonzalez",
    "email": "manuel@example.com",
    "first_name": "Manuel",
    "last_name": "Gonzalez",
    "role": "user",
    "active": true
  }'
```

List users:

```bash
curl "http://localhost:8080/users?skip=0&limit=50"
```

Filter users:

```bash
curl "http://localhost:8080/users?role=admin&active=true"
```

Get one user:

```bash
curl http://localhost:8080/users/1
```

Update a user:

```bash
curl -X PATCH http://localhost:8080/users/1 \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Manu", "role": "admin"}'
```

Delete a user:

```bash
curl -X DELETE http://localhost:8080/users/1
```

Additional executable examples are available in [`docs/api-examples.http`](docs/api-examples.http).

## Swagger and Postman

The deployed API documentation is available at:

- Swagger UI: <https://user-management-api-kfgfcpryhq-uc.a.run.app/docs>
- ReDoc: <https://user-management-api-kfgfcpryhq-uc.a.run.app/redoc>
- OpenAPI JSON: <https://user-management-api-kfgfcpryhq-uc.a.run.app/openapi.json>

Repository artifacts:

- Swagger/OpenAPI notes: [`docs/swagger.md`](docs/swagger.md)
- Postman collection: [`docs/postman_collection.json`](docs/postman_collection.json)

## Tests

Run the automated test suite:

```bash
pytest --cov=app --cov-report=term-missing
```

The suite covers:

- Health check.
- User creation.
- Duplicate username and email errors.
- Request validation errors.
- Listing with filters.
- Get by id.
- Partial update.
- Delete and not-found behavior.
- OpenAPI route documentation.

Static analysis:

```bash
ruff check .
```

Architecture details are documented in [`docs/architecture.md`](docs/architecture.md).

## Cloud Build and Deployment

The `cloudbuild.yaml` pipeline:

1. Installs dependencies.
2. Runs tests with coverage.
3. Builds the Docker image.
4. Pushes it to Artifact Registry.
5. Runs Alembic migrations through a Cloud Run Job.
6. Deploys to Cloud Run.

Before running Cloud Build, create an Artifact Registry repository named `apps` and store the production database URL in Secret Manager:

```bash
gcloud artifacts repositories create apps \
  --repository-format=docker \
  --location=us-central1

printf "%s" "postgresql+psycopg://USER:PASSWORD@HOST:5432/DB" | \
  gcloud secrets create user-management-database-url --data-file=-
```

Submit the build:

```bash
gcloud builds submit \
  --substitutions=_REGION=us-central1,_SERVICE_NAME=user-management-api,_ARTIFACT_REPOSITORY=apps,_DATABASE_URL_SECRET=user-management-database-url
```

Detailed deployment instructions are available in [`docs/deployment-gcp.md`](docs/deployment-gcp.md).

## Git Workflow

Suggested branch structure:

- `main`
- `feature/project-setup`
- `feature/database-migrations`
- `feature/api-hardening`
- `feature/documentation`
- `feature/cloud-deployment`

Each branch should be merged through a Pull Request with a clear description and test evidence.

## Challenge Submission

Submit only once to the challenge endpoint:

```bash
curl -X POST https://advana-challenge-check-api-cr-k4hdbggvoq-uc.a.run.app/software-engineer \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Manuel Gonzalez",
    "mail": "YOUR_REGISTERED_EMAIL",
    "github_url": "https://github.com/ManuelGonzalez/user-management-api.git",
    "api_url": "YOUR_CLOUD_RUN_URL"
  }'
```
