from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import Response

from app.config import settings
from app.logging import configure_logging, logger
from app.middleware import ObservabilityMiddleware
from app.health import router as health_router
from app.metrics import metrics_endpoint


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("service_starting", app=settings.app_name, env=settings.environment)
    yield
    logger.info("service_stopping")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        docs_url="/docs" if settings.debug else None,
        redoc_url=None,
        lifespan=lifespan,
    )

    app.add_middleware(ObservabilityMiddleware)
    app.include_router(health_router)

    if settings.metrics_enabled:
        app.add_route("/metrics", lambda request: metrics_endpoint())

    return app


app = create_app()
