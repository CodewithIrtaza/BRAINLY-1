"""Security utilities: JWT, password hashing, HMAC, widget tokens."""

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


# JWT
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 30


class TokenData(BaseModel):
    """Decoded JWT token data."""

    sub: str  # user_id
    org_id: str
    type: str  # "access" | "refresh"
    exp: int


def create_access_token(user_id: UUID, org_id: UUID) -> str:
    """Create a short-lived access token."""
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "sub": str(user_id),
        "org_id": str(org_id),
        "type": "access",
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(to_encode, settings.get_required("JWT_SECRET"), algorithm=ALGORITHM)


def create_refresh_token(user_id: UUID, org_id: UUID) -> str:
    """Create a long-lived refresh token."""
    expire = datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {
        "sub": str(user_id),
        "org_id": str(org_id),
        "type": "refresh",
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(to_encode, settings.get_required("JWT_REFRESH_SECRET"), algorithm=ALGORITHM)


def decode_token(token: str, token_type: str = "access") -> TokenData:
    """Decode and validate a JWT token.

    ``access`` and ``email_verification`` tokens are signed with ``JWT_SECRET``;
    ``refresh`` tokens are signed with ``JWT_REFRESH_SECRET``.
    """
    secret_key = "JWT_REFRESH_SECRET" if token_type == "refresh" else "JWT_SECRET"
    secret = settings.get_required(secret_key)
    try:
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        if payload.get("type") != token_type:
            raise JWTError("Invalid token type")
        return TokenData(**payload)
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e


# HTTP Bearer for access tokens
bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    """Extract user_id from access token."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token_data = decode_token(credentials.credentials, "access")
    return UUID(token_data.sub)


async def get_current_org_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    """Extract org_id from access token."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token_data = decode_token(credentials.credentials, "access")
    return UUID(token_data.org_id)


# Widget Token (HMAC-signed)
WIDGET_TOKEN_PREFIX = "wgt_"


def generate_widget_token(org_id: UUID, name: str = "production") -> tuple[str, str]:
    """Generate a widget token and its hash for storage.

    Returns:
        (widget_token, token_hash)
    """
    raw = secrets.token_urlsafe(32)
    widget_token = f"{WIDGET_TOKEN_PREFIX}{raw}"
    token_hash = hmac.new(
        settings.get_required("WIDGET_TOKEN_SECRET").encode(),
        widget_token.encode(),
        hashlib.sha256,
    ).hexdigest()
    return widget_token, token_hash


def verify_widget_token(widget_token: str, token_hash: str) -> bool:
    """Verify a widget token against its stored hash."""
    expected_hash = hmac.new(
        settings.get_required("WIDGET_TOKEN_SECRET").encode(),
        widget_token.encode(),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected_hash, token_hash)


def extract_widget_token(request: Request) -> str:
    """Extract widget_token from Authorization header or query param."""
    # Check Authorization header: Bearer <widget_token>
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        token = auth[7:]
        if token.startswith(WIDGET_TOKEN_PREFIX):
            return token
    # Check query param
    token = request.query_params.get("widget_token")
    if token and token.startswith(WIDGET_TOKEN_PREFIX):
        return token
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing or invalid widget_token",
    )


# Service-to-service JWT (for pg_cron jobs)
SERVICE_JWT_SUB = "worker"
SERVICE_JWT_EXPIRE_MINUTES = 10


def create_service_token(org_id: UUID) -> str:
    """Create a service-to-service JWT for internal workers."""
    expire = datetime.now(UTC) + timedelta(minutes=SERVICE_JWT_EXPIRE_MINUTES)
    to_encode = {
        "sub": SERVICE_JWT_SUB,
        "org_id": str(org_id),
        "type": "service",
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(to_encode, settings.get_required("JWT_SECRET"), algorithm=ALGORITHM)


def verify_service_token(token: str) -> UUID:
    """Verify a service token and return org_id."""
    try:
        payload = jwt.decode(token, settings.get_required("JWT_SECRET"), algorithms=[ALGORITHM])
        if payload.get("sub") != SERVICE_JWT_SUB or payload.get("type") != "service":
            raise JWTError("Invalid service token")
        return UUID(payload["org_id"])
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid service token",
        ) from e
