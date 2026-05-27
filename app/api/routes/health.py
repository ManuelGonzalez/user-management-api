from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return application health status for load balancers and uptime checks."""

    return {"status": "ok"}

