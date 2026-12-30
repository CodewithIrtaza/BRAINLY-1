"""Database connection and session management."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.core.config import settings

_engine: AsyncEngine | None = None
_async_session_factory: async_sessionmaker | None = None


def _get_engine() -> AsyncEngine:
    """Get or create the async SQLAlchemy engine (lazy initialization)."""
    global _engine
    if _engine is None:
        if not settings.DATABASE_URL:
            raise RuntimeError("DATABASE_URL is not set. Cannot create database engine.")
        _engine = create_async_engine(
            settings.DATABASE_URL,
            echo=settings.ENVIRONMENT == "development",
            poolclass=NullPool,  # Neon handles pooling
            connect_args={"statement_cache_size": 0},  # Required for pgbouncer
        )
    return _engine


def _get_session_factory() -> async_sessionmaker:
    """Get or create the async session factory."""
    global _async_session_factory
    if _async_session_factory is None:
        _async_session_factory = async_sessionmaker(
            _get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _async_session_factory


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database sessions."""
    async with _get_session_factory()() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_session_context() -> AsyncGenerator[AsyncSession, None]:
    """Context manager for database sessions outside of FastAPI."""
    async with _get_session_factory()() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def db_health() -> str:
    """Return "connected" if SELECT 1 succeeds against the DB, else "disconnected".

    Every failure path (missing DATABASE_URL, connection refused, query error)
    is caught and reported as "disconnected" — this endpoint never 500s.
    """
    try:
        async with get_session_context() as session:
            await session.execute(text("SELECT 1"))
        return "connected"
    except Exception:
        return "disconnected"


async def dispose_engine() -> None:
    """Dispose the engine (for shutdown)."""
    global _engine
    if _engine is not None:
        await _engine.dispose()
        _engine = None
