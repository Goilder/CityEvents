"""Health check for the launcher and API clients."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Confirm that the local API is ready to serve requests."""
    return {"status": "ok"}
