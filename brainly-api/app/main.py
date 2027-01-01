"""Brainly API - FastAPI application entry point."""

from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.routes import (
    actions,
    admin,
    analytics,
    auth,
    billing,
    brand,
    conversations,
    exports,
    knowledge,
    leads,
    org,
    playground,
    webhooks,
    whatsapp,
    widget,
)
from app.core.config import settings
from app.core.database import db_health, dispose_engine
from app.core.rls import RLSMiddleware
from app.services.billing.manager import QuotaExceeded


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown
    await dispose_engine()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Brainly API",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    )

    # CORS
    origins = [settings.FRONTEND_URL, settings.DASHBOARD_URL]
    origins = [o for o in origins if o] or ["*"]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # RLS Middleware - must be added before routes
    app.add_middleware(RLSMiddleware)

    # Shared error format (TECH_DESIGN §5): every HTTPException returns
    # {error:{code,message,details,request_id}} instead of {"detail": ...}.
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        code_map = {
            status.HTTP_400_BAD_REQUEST: "VALIDATION_ERROR",
            status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
            status.HTTP_403_FORBIDDEN: "FORBIDDEN",
            status.HTTP_404_NOT_FOUND: "NOT_FOUND",
            status.HTTP_409_CONFLICT: "QUOTA_EXCEEDED",
            status.HTTP_422_UNPROCESSABLE_ENTITY: "VALIDATION_ERROR",
            status.HTTP_429_TOO_MANY_REQUESTS: "RATE_LIMITED",
            status.HTTP_502_BAD_GATEWAY: "PROVIDER_ERROR",
        }
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": code_map.get(exc.status_code, "INTERNAL_ERROR"),
                    "message": exc.detail if isinstance(exc.detail, str) else str(exc.detail),
                    "details": exc.detail if isinstance(exc.detail, dict) else {},
                    "request_id": str(uuid4()),
                }
            },
        )

    @app.exception_handler(QuotaExceeded)
    async def quota_exceeded_handler(
        request: Request, exc: QuotaExceeded
    ) -> JSONResponse:
        """TECH_DESIGN §5 shared error format for QUOTA_EXCEEDED (409)."""
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": "Quota exceeded",
                    "details": {},
                    "request_id": str(uuid4()),
                }
            },
        )

    # Health endpoints (no auth, no RLS)
    @app.get("/")
    async def root():
        return {"message": "Brainly API", "version": "1.0.0"}

    @app.get("/healthz")
    async def healthz():
        db = await db_health()
        return {"status": "ok", "version": "1.0.0", "db": db}

    # API routes
    app.include_router(auth.router, prefix="/auth", tags=["auth"])
    app.include_router(org.router, prefix="/api/v1/org", tags=["org"])
    app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["knowledge"])
    app.include_router(widget.router, prefix="/api/v1/widget", tags=["widget"])
    app.include_router(conversations.router, prefix="/api/v1/conversations", tags=["conversations"])
    app.include_router(leads.router, prefix="/api/v1/leads", tags=["leads"])
    app.include_router(actions.router, prefix="/api/v1/actions", tags=["actions"])
    app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
    app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])
    app.include_router(playground.router, prefix="/api/v1/playground", tags=["playground"])
    app.include_router(brand.router, prefix="/api/v1/brand", tags=["brand"])
    app.include_router(exports.router, prefix="/api/v1/exports", tags=["exports"])
    app.include_router(webhooks.router, prefix="/api/v1/webhooks", tags=["webhooks"])
    app.include_router(whatsapp.router, prefix="/api/v1/whatsapp", tags=["whatsapp"])
    app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])

    return app


app = create_app()
