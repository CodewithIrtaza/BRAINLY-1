"""Configuration settings for Brainly API."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # Environment
    ENVIRONMENT: str = Field(default="development", description="development|staging|production")
    APP_BASE_URL: str = Field(default="", description="Public API URL")
    DASHBOARD_URL: str = Field(default="", description="Public dashboard URL")
    FRONTEND_URL: str = Field(default="", description="Widget origin for CORS")

    # Database
    DATABASE_URL: str = Field(default="", description="Neon Postgres connection (pooled)")
    DATABASE_URL_DIRECT: str = Field(
        default="", description="Neon direct connection (pg_cron, bulk)"
    )

    # Redis
    REDIS_URL: str = Field(default="", description="Upstash Redis connection string")

    # LLM Providers
    OPENAI_API_KEY: str = Field(default="", description="OpenAI secret key")
    GROQ_API_KEY: str = Field(default="", description="Groq secret key")
    NVIDIA_API_KEY: str = Field(default="", description="NVIDIA NIM secret key")
    NVIDIA_BASE_URL: str = Field(default="", description="NVIDIA NIM endpoint base URL")

    # Email
    RESEND_API_KEY: str = Field(default="", description="Resend API key")
    RESEND_DOMAIN: str = Field(default="", description="Verified sending domain")

    # Cloudflare R2
    R2_ACCOUNT_ID: str = Field(default="", description="Cloudflare account ID")
    R2_ACCESS_KEY_ID: str = Field(default="", description="R2 access key")
    R2_SECRET_ACCESS_KEY: str = Field(default="", description="R2 secret key")
    R2_BUCKET_NAME: str = Field(default="", description="Bucket for uploads")

    # Billing - Polar.sh (Global)
    POLAR_ACCESS_TOKEN: str = Field(default="", description="Polar.sh API token")
    POLAR_WEBHOOK_SECRET: str = Field(default="", description="Polar webhook signing secret")

    # Billing - XPay (Local PKR)
    XPAY_API_KEY: str = Field(default="", description="XPay API key")
    XPAY_WEBHOOK_SECRET: str = Field(default="", description="XPay webhook secret")

    # WhatsApp
    WHATSAPP_APP_ID: str = Field(default="", description="Meta App ID")
    WHATSAPP_APP_SECRET: str = Field(default="", description="Meta App Secret")
    WHATSAPP_WEBHOOK_VERIFY_TOKEN: str = Field(
        default="", description="Random string for webhook verify"
    )

    # Analytics
    POSTHOG_API_KEY: str = Field(default="", description="PostHog project API key")
    POSTHOG_HOST: str = Field(default="", description="PostHog instance URL (self-hosted)")

    # Observability
    SENTRY_DSN: str = Field(default="", description="Sentry DSN")
    LOGFIRE_TOKEN: str = Field(default="", description="Logfire write token")

    # Auth & Security
    JWT_SECRET: str = Field(default="", description="HS256 secret for access tokens")
    JWT_REFRESH_SECRET: str = Field(default="", description="HS256 secret for refresh tokens")
    WIDGET_TOKEN_SECRET: str = Field(default="", description="HMAC key for widget tokens")
    ENCRYPTION_KEY: str = Field(default="", description="Fernet key for WA tokens")

    # Embeddings
    EMBEDDING_MODEL: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2", description="Embedding model name"
    )
    EMBEDDING_DIM: int = Field(default=384, description="Embedding dimension")

    # App
    APP_SECRET_KEY: str = Field(default="", description="General app secret key")

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "staging", "production"}
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}")
        return v

    def get_required(self, key: str) -> str:
        """Get a required setting, raising a clear error if missing."""
        value = getattr(self, key, "")
        if not value:
            raise RuntimeError(
                f"Required setting '{key}' is not set. "
                f"Add it to .env or the environment. "
                f"See docs/ENV_GUIDE.md for how to obtain it."
            )
        return value

    def get_optional(self, key: str) -> str | None:
        """Get an optional setting, returning None if empty."""
        value = getattr(self, key, "")
        return value if value else None


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()


settings = get_settings()
