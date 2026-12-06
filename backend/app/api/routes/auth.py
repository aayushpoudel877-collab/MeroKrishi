"""Registration, login and current-account endpoints."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import BearerCredentials, CurrentUser, token_fingerprint
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.db.models import RevokedAccessToken, User
from app.db.session import get_db
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["authentication"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: RegisterRequest, db: DatabaseSession) -> User:
    """Create a farmer account; public requests cannot assign administrator roles."""
    normalized_email = str(payload.email).strip().lower()
    existing_user = db.scalar(select(User).where(func.lower(User.email) == normalized_email))
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        full_name=payload.full_name,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role="farmer",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        ) from None
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DatabaseSession) -> TokenResponse:
    """Authenticate an active account and return a short-lived bearer token."""
    normalized_email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(func.lower(User.email) == normalized_email))
    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token, expires_in = create_access_token(user.id)
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.get("/me", response_model=UserResponse)
def read_current_user(user: CurrentUser) -> User:
    """Return the authenticated user's safe public profile."""
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    _user: CurrentUser, credentials: BearerCredentials, db: DatabaseSession
) -> Response:
    """Revoke the current signed token without affecting other sessions."""
    assert credentials is not None
    token = credentials.credentials
    # CurrentUser has already validated this token, including its signature and expiry.
    expires_at = datetime.fromtimestamp(decode_access_token(token, verify_expiry=False)["exp"], UTC)
    db.execute(delete(RevokedAccessToken).where(RevokedAccessToken.expires_at <= datetime.now(UTC)))
    db.add(RevokedAccessToken(digest=token_fingerprint(token), expires_at=expires_at))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()  # A concurrent logout can already have revoked this fingerprint.
    return Response(status_code=status.HTTP_204_NO_CONTENT)
