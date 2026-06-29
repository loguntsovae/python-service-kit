from fastapi import APIRouter
from fastapi.responses import JSONResponse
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


@router.get("/ready", tags=["observability"])
async def readiness():
    """Readiness probe — returns 200 only when all dependencies are reachable."""
    checks: dict[str, str] = {}
    db_ok = await check_db_connection()
    checks["database"] = "ok" if db_ok else "error"

    payload = ReadyResponse(status="ok" if all(v == "ok" for v in checks.values()) else "degraded", checks=checks)
    status_code = 200 if payload.status == "ok" else 503
    return JSONResponse(status_code=status_code, content=payload.model_dump())
