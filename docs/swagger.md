# Swagger / OpenAPI

FastAPI exposes interactive API documentation automatically.

## Deployed API

- Swagger UI: <https://user-management-api-kfgfcpryhq-uc.a.run.app/docs>
- ReDoc: <https://user-management-api-kfgfcpryhq-uc.a.run.app/redoc>
- OpenAPI JSON: <https://user-management-api-kfgfcpryhq-uc.a.run.app/openapi.json>

## Local API

Run the service:

```bash
uvicorn app.main:app --reload
```

Then open:

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- OpenAPI JSON: <http://localhost:8000/openapi.json>

When using Docker Compose, the local base URL is `http://localhost:8080`.

