from fastapi import APIRouter
from pydantic import BaseModel
from app.db import check_db_connection

router = APIRouter()


class HealthResponse(BaseModel):
    status: str


class ReadyResponse(BaseModel):
    status: str
    checks: dict[str, str]


@router.get("/health", response_model=HealthResponse, tags=["observability"])
async def liveness() -> HealthResponse:
    """Liveness probe — returns 200 if the process is alive."""
    return HealthResponse(status="ok")


@router.get("/ready", response_model=ReadyResponse, tags=["observability"])
async def readiness() -> ReadyResponse:
    """Readiness probe — returns 200 only when all dependencies are reachable."""
    checks: dict[str, str] = {}
    db_ok = await check_db_connection()
    checks["database"] = "ok" if db_ok else "error"

    if all(v == "ok" for v in checks.values()):
        return ReadyResponse(status="ok", checks=checks)

    from fastapi import HTTPException
    raise HTTPException(status_code=503, detail=ReadyResponse(status="degraded", checks=checks).model_dump())
