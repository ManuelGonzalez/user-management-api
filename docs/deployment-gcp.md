# GCP Deployment Guide

This guide describes a production-oriented deployment path using Cloud Run, Artifact Registry, Secret Manager, Cloud Build and a PostgreSQL database.

## Target Architecture

```mermaid
flowchart LR
    Developer["Developer / GitHub"] --> CloudBuild["Cloud Build"]
    CloudBuild --> Tests["pytest + ruff"]
    CloudBuild --> ArtifactRegistry["Artifact Registry"]
    CloudBuild --> MigrationJob["Cloud Run Job: Alembic migrations"]
    CloudBuild --> CloudRun["Cloud Run service"]
    SecretManager["Secret Manager"] --> MigrationJob
    SecretManager --> CloudRun
    MigrationJob --> CloudSQL["PostgreSQL / Cloud SQL"]
    CloudRun --> CloudSQL
```

## Required APIs

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  secretmanager.googleapis.com \
  sqladmin.googleapis.com
```

## Artifact Registry

```bash
gcloud artifacts repositories create apps \
  --repository-format=docker \
  --location=us-central1
```

## Database

Use a PostgreSQL database. A production deployment can use Cloud SQL. The application only requires a SQLAlchemy-compatible `DATABASE_URL`.

Example format:

```text
postgresql+psycopg://USER:PASSWORD@HOST:5432/DB_NAME
```

Store the URL in Secret Manager:

```bash
printf "%s" "postgresql+psycopg://USER:PASSWORD@HOST:5432/DB_NAME" | \
  gcloud secrets create user-management-database-url --data-file=-
```

Grant the Cloud Build service account access to read the secret and deploy Cloud Run services/jobs.

## Cloud Build

Submit the build:

```bash
gcloud builds submit \
  --substitutions=_REGION=us-central1,_SERVICE_NAME=user-management-api,_ARTIFACT_REPOSITORY=apps,_DATABASE_URL_SECRET=user-management-database-url
```

The pipeline performs:

1. Dependency installation.
2. Test execution with coverage.
3. Docker image build.
4. Image push to Artifact Registry.
5. Alembic migration execution through a Cloud Run Job.
6. Cloud Run service deployment.

## Runtime Configuration

Production environment variables:

| Variable | Value |
| --- | --- |
| `ENVIRONMENT` | `production` |
| `LOG_LEVEL` | `INFO` |
| `AUTO_CREATE_TABLES` | `false` |
| `DATABASE_URL` | Secret Manager value |

## Post-Deployment Smoke Test

```bash
API_URL="$(gcloud run services describe user-management-api --region=us-central1 --format='value(status.url)')"
curl "$API_URL/health"
curl "$API_URL/docs"
```

## Rollback Strategy

Cloud Run keeps revisions. If a deployment fails after release, roll traffic back to the previous healthy revision:

```bash
gcloud run services update-traffic user-management-api \
  --region=us-central1 \
  --to-revisions=PREVIOUS_REVISION=100
```

Database migrations should be backward-compatible when possible. Destructive schema changes should be split into multiple releases.

