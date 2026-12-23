"""Brainly API - FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import dispose_engine
from app.core.rls import RLSMiddleware
from app.api.v1.routes import auth, org, knowledge, widget, conversations, leads, actions, analytics, billing, playground, brand, exports, webhooks, admin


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
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL, settings.DASHBOARD_URL] if settings.FRONTEND_URL and settings.DASHBOARD_URL else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # RLS Middleware - must be added before routes
    app.add_middleware(RLSMiddleware)

    # Health endpoints (no auth, no RLS)
    @app.get("/")
    async def root():
        return {"message": "Brainly API", "version": "1.0.0"}

    @app.get("/healthz")
    async def healthz():
        return {"status": "ok", "version": "1.0.0", "db": "connected"}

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
    app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])

    return app


app = create_app()