"""Auth request/response schemas (T02)."""

import re
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email(value: str) -> str:
    if not value or not _EMAIL_RE.match(value):
        raise ValueError("Invalid email address")
    return value


class EmailRequest(BaseModel):
    """Base model with a lenient email validator (accepts e.g. @brainly.local)."""

    email: str

    @field_validator("email")
    @classmethod
    def _validate_email(cls, value: str) -> str:
        return _validate_email(value)


class RegisterRequest(EmailRequest):
    password: str = Field(min_length=6, description="Password must be at least 6 characters")


class RegisterResponse(BaseModel):
    user_id: UUID
    message: str


class LoginRequest(EmailRequest):
    password: str
    totp: str | None = None


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str


class VerifyRequest(BaseModel):
    token: str


class VerifyResponse(BaseModel):
    access_token: str
    refresh_token: str
