from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness only: deliberately independent of the weather provider."""
    return {"status": "ok"}
