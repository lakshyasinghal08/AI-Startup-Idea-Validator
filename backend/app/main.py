"""
FastAPI Application Entry Point
===============================
Purpose:
    Initializes the FastAPI ASGI web application, configures CORS policies,
    registers domain routes, and establishes lifespan lifecycle hooks.

Milestone Notes:
    - Milestone 1: Production-ready application factory with health, idea, and search routers.
    - Future Milestones: Attach database lifespan managers and background task brokers.
"""

import re
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import (
    advisor_router,
    feedback_router,
    health_router,
    idea_router,
    search_router,
)
from app.core.config import settings
from app.core.logging import logger, request_id_ctx
from app.core.security import InMemoryRateLimiter

_SAFE_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{4,64}$")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager for startup and shutdown events.
    """
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME}")
    logger.info(f"Environment: {settings.ENVIRONMENT} | Port: {settings.PORT}")
    logger.info(f"API Docs available at: http://localhost:{settings.PORT}/docs")
    logger.info(f"CORS Origins: {settings.get_cors_origins()}")
    logger.info("=" * 60)

    yield  # Application processes requests during this block

    logger.info("Shutting down application gracefully...")


def create_application() -> FastAPI:
    """
    Application factory configuring middleware and routing endpoints.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        description=(
            "Enterprise Multi-Agent AI system for validating startup ideas, "
            "sizing target markets, benchmarking competitors, synthesizing SWOT dossiers, "
            "scoping MVPs, designing Go-To-Market strategies, and conversational advisory. "
            "Infosys Springboard Virtual Internship 7.0 - Milestone 3."
        ),
        version="1.2.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    app.state.rate_limiter = InMemoryRateLimiter()

    # Cross-Origin Resource Sharing (CORS) Middleware
    # Allow configured origins, localhost, and all vercel.app preview/production domains
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.get_cors_origins(),
        allow_origin_regex=r"https://.*\.vercel\.app",
        allow_credentials=True,
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Response-Time-Ms"],
    )

    @app.middleware("http")
    async def observability_and_security_middleware(request: Request, call_next):
        """
        Bind correlation X-Request-ID, enforce lightweight sliding-window rate limits
        outside test runs, measure response time, and attach defensive HTTP headers.
        """
        incoming_id = (request.headers.get("X-Request-ID") or "").strip()
        req_id = incoming_id if _SAFE_REQUEST_ID_RE.match(incoming_id) else f"req_{uuid.uuid4().hex[:12]}"
        token = request_id_ctx.set(req_id)
        start_time = time.perf_counter()

        try:
            env_name = (settings.ENVIRONMENT or "").strip().lower()
            rate_limit_active = settings.RATE_LIMIT_ENABLED and env_name != "test"
            if rate_limit_active and request.method != "OPTIONS" and not request.url.path.rstrip("/").endswith("/health"):
                client_host = request.client.host if request.client else "unknown"
                is_heavy_ai = request.url.path.endswith("/idea/validate") or request.url.path.endswith("/advisor/chat")
                bucket_name = f"{client_host}:{'pipeline' if is_heavy_ai else 'general'}"
                limit = (
                    settings.RATE_LIMIT_PIPELINE_PER_MINUTE
                    if is_heavy_ai
                    else settings.RATE_LIMIT_GENERAL_PER_MINUTE
                )
                allowed, retry_after = app.state.rate_limiter.check(bucket_name, limit=limit, window_seconds=60)
                if not allowed:
                    logger.warning(
                        "[RateLimit] Throttled %s %s for client=%s (retry_after=%ss)",
                        request.method,
                        request.url.path,
                        client_host,
                        retry_after,
                    )
                    return JSONResponse(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        content={"error": "Too many requests. Please wait before retrying."},
                        headers={
                            "Retry-After": str(retry_after),
                            "X-Request-ID": req_id,
                            "X-Content-Type-Options": "nosniff",
                        },
                    )

            response = await call_next(request)
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

            response.headers["X-Request-ID"] = req_id
            response.headers["X-Response-Time-Ms"] = str(elapsed_ms)
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

            if request.url.path.rstrip("/").endswith("/health"):
                logger.debug("%s %s -> %s (%sms)", request.method, request.url.path, response.status_code, elapsed_ms)
            else:
                logger.info("%s %s -> %s (%sms)", request.method, request.url.path, response.status_code, elapsed_ms)
            return response
        finally:
            request_id_ctx.reset(token)

    # Register Domain API Routers with Versioned Prefix (/api/v1)
    app.include_router(health_router, prefix=settings.API_PREFIX)
    app.include_router(idea_router, prefix=settings.API_PREFIX)
    app.include_router(search_router, prefix=settings.API_PREFIX)
    app.include_router(advisor_router, prefix=settings.API_PREFIX)
    app.include_router(feedback_router, prefix=settings.API_PREFIX)

    # Universal Route Aliases without /api/v1 prefix for direct client requests
    # Guarantees that /idea/validate, /health, /search/market, /advisor/chat, /feedback succeed alongside /api/v1/...
    app.include_router(health_router)
    app.include_router(idea_router)
    app.include_router(search_router)
    app.include_router(advisor_router)
    app.include_router(feedback_router)

    # Standardized Exception Handling for Clean JSON Error Envelopes
    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail},
            headers=exc.headers,
        )

    # Root Endpoint
    @app.get(
        "/",
        status_code=status.HTTP_200_OK,
        tags=["Root"],
        summary="Service Root Status",
    )
    async def root():
        return JSONResponse(
            content={
                "project": settings.APP_NAME,
                "version": "1.2.0",
                "status": "online",
                "docs": "/docs",
                "health": f"{settings.API_PREFIX}/health/",
            }
        )

    return app


# Application singleton instance for ASGI servers (Uvicorn / Gunicorn)
app = create_application()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
