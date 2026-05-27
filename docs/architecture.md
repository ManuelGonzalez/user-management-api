# Architecture

## Context

The service exposes a REST API for managing users. It is designed as a stateless HTTP application that can run locally, in Docker, or in Google Cloud Run.

## Component View

```mermaid
flowchart LR
    Client["API client"] --> FastAPI["FastAPI application"]
    FastAPI --> Routes["Route handlers"]
    Routes --> Schemas["Pydantic schemas"]
    Routes --> Repository["User repository"]
    Repository --> SQLAlchemy["SQLAlchemy ORM"]
    SQLAlchemy --> Database["PostgreSQL / SQLite"]
    CloudBuild["Cloud Build"] --> Docker["Docker image"]
    Docker --> CloudRun["Cloud Run service"]
    CloudRun --> Database
```

## Code Organization

- `app/main.py`: application factory, lifecycle and exception hooks.
- `app/api/routes`: HTTP endpoints.
- `app/schemas`: request and response contracts.
- `app/models`: SQLAlchemy persistence models.
- `app/repositories`: database access logic.
- `app/core`: settings and logging.
- `app/db`: database session and metadata.
- `migrations`: Alembic migration environment and versioned schema changes.
- `tests`: API-level regression tests using FastAPI's test client.

## Main Decisions

### FastAPI

FastAPI fits the challenge because it provides OpenAPI documentation, type-driven validation and a small amount of framework overhead. The result is easy to review and easy to run.

### PostgreSQL

User management is transactional. PostgreSQL gives strong consistency, uniqueness constraints and managed options in GCP through Cloud SQL.

### SQLAlchemy

SQLAlchemy keeps database access explicit and portable. It also integrates well with Alembic migrations.

### Alembic

The service includes Alembic because production systems should evolve schema through versioned migrations instead of relying only on application startup table creation.

### Cloud Run

Cloud Run is a good fit because the API is stateless. It supports container deployments, scale-to-zero and simple integration with Cloud Build.

## Alternatives Evaluated

### Apache Spark, Beam and PySpark

These tools are useful for large-scale batch or streaming data pipelines. They were intentionally not used because this challenge is a CRUD API with transactional access patterns. Adding them would increase cost and complexity without improving correctness or maintainability.

### NoSQL Database

A document database could store user profiles, but the challenge benefits from relational uniqueness constraints for `username` and `email`. PostgreSQL is the simpler and safer choice.

### Full Authentication

Authentication and authorization are important for a real user-management platform. They were not implemented because the challenge scope is CRUD user profile management, but the design keeps route-level extension points where authentication dependencies could be added.

## Error Handling

The API returns:

- `404` when a user does not exist.
- `409` when `username` or `email` already exists.
- `422` when FastAPI/Pydantic validation rejects a request.

Validation failures are logged and then returned using FastAPI's standard response format.

## Scalability Notes

- The application is stateless and horizontally scalable.
- Database connection pooling is handled by SQLAlchemy.
- Read filters and pagination avoid unbounded list responses.
- Cloud Run can scale instances based on request traffic.
- Cloud SQL should be sized and monitored based on real traffic and query latency.

## Operational Notes

- Logs are emitted as JSON for easier ingestion by Cloud Logging.
- `/health` can be used by uptime checks and load balancers.
- Secrets should be provided through Secret Manager or Cloud Run environment configuration, not committed to the repository.
- Schema changes should be applied using Alembic before or during deployment.

