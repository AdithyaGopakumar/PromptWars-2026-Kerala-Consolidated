"""
FastAPI application factory.

Creates and configures the FastAPI app with all middleware,
exception handlers, routes, and lifespan hooks.

Usage:
    from main import create_app
    app = create_app()
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded

from app.api.v1.router import v1_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.lifecycle import lifespan

from app.core.middleware.rate_limiter import limiter, rate_limit_exceeded_handler
from app.core.middleware.request_logger import RequestLoggerMiddleware


def _configure_logging(settings) -> None:
    """Set up structured logging with the configured log level."""
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s │ %(levelname)-8s │ %(name)s │ %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def create_app() -> FastAPI:
    """
    Build and return the fully configured FastAPI application.

    Wiring order:
        1. Configuration & logging
        2. FastAPI instance with lifespan
        3. Rate limiter state
        4. CORS middleware        (outermost)
        5. Request logger         (innermost)
        6. Exception handlers
        7. API routes

    Auth is handled per-route via dependencies, not globally.
    """
    settings = get_settings()

    # ─── 1. Logging ───
    _configure_logging(settings)
    logger = logging.getLogger(__name__)

    # ─── 2. FastAPI instance ───
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    # ─── 3. Rate limiter ───
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

    # ─── 4. CORS (outermost middleware) ───
    origins = settings.ALLOWED_ORIGINS
    if isinstance(origins, str):
        origins = [o.strip() for o in origins.split(",") if o.strip()]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Process-Time"],
    )

    # ─── 5. Request logger ───
    app.add_middleware(RequestLoggerMiddleware)

    # ─── 6. Exception handlers ───
    register_exception_handlers(app)

    # ─── 7. Routes ───
    app.include_router(v1_router)

    logger.info(
        "Application created: %s v%s (%s)",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.ENVIRONMENT,
    )

    return app


# Module-level app instance for uvicorn
app = create_app()
