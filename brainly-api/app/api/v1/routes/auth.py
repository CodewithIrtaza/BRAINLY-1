"""Auth routes: register, login, email verification (T02)."""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.core import Organization, User
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    VerifyRequest,
    VerifyResponse,
)

router = APIRouter(prefix="", tags=["auth"])

REFRESH_TOKEN_COOKIE = "refresh_token"


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisterResponse,
)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> RegisterResponse:
    """Register a new owner and auto-create their organization (MVP: org_id = user_id)."""
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalars().first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user_id = uuid4()
    local_part = payload.email.split("@")[0]
    db.add(
        User(
            id=user_id,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            is_verified=False,
        )
    )
    db.add(
        Organization(
            id=user_id,
            name=local_part,
            slug=local_part,
            plan="free",
            credits_monthly=500,
        )
    )
    await db.commit()
    return RegisterResponse(user_id=user_id, message="verify_email")


@router.post("/login", response_model=LoginResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    """Log in an owner with email + password. Refresh token is set as an HttpOnly cookie."""
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalars().first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user.id, user.id)
    refresh_token = create_refresh_token(user.id, user.id)
    response.set_cookie(
        REFRESH_TOKEN_COOKIE,
        refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
    )
    return LoginResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/verify", response_model=VerifyResponse)
async def verify(
    payload: VerifyRequest,
    db: AsyncSession = Depends(get_db),
) -> VerifyResponse:
    """Verify an email-verification token, mark the owner verified, issue session tokens."""
    token_data = decode_token(payload.token, "email_verification")
    user_id = UUID(token_data.sub)

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_verified = True
    await db.commit()

    access_token = create_access_token(user_id, user_id)
    refresh_token = create_refresh_token(user_id, user_id)
    return VerifyResponse(access_token=access_token, refresh_token=refresh_token)
