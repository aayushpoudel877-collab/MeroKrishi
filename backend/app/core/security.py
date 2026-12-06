"""Password hashing and signed access-token utilities."""

import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash

load_dotenv()

password_hasher = PasswordHash.recommended()
JWT_ALGORITHM = "HS256"
JWT_ISSUER = "merokrishi-api"
DEFAULT_ACCESS_TOKEN_MINUTES = 30


def get_jwt_secret() -> str:
    """Return the configured signing secret or fail closed when it is absent."""
    secret = os.getenv("MEROKRISHI_JWT_SECRET")
    if not secret:
        raise RuntimeError("MEROKRISHI_JWT_SECRET must be configured before starting authentication")
    if len(secret.encode("utf-8")) < 32:
        raise RuntimeError("MEROKRISHI_JWT_SECRET must contain at least 32 bytes")
    return secret


def get_access_token_minutes() -> int:
    """Read and validate the access-token lifetime."""
    raw_value = os.getenv("MEROKRISHI_ACCESS_TOKEN_MINUTES", str(DEFAULT_ACCESS_TOKEN_MINUTES))
    try:
        minutes = int(raw_value)
    except ValueError as exc:
        raise RuntimeError("MEROKRISHI_ACCESS_TOKEN_MINUTES must be an integer") from exc
    if not 1 <= minutes <= 1440:
        raise RuntimeError("Access-token lifetime must be between 1 and 1440 minutes")
    return minutes


def hash_password(password: str) -> str:
    """Hash a password using the recommended Argon2 configuration."""
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password without exposing hash comparison details."""
    try:
        return password_hasher.verify(password, password_hash)
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int) -> tuple[str, int]:
    """Create a signed, time-limited access token for a user."""
    lifetime_minutes = get_access_token_minutes()
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=lifetime_minutes)
    claims = {
        "sub": str(user_id),
        "jti": uuid4().hex,
        "type": "access",
        "iss": JWT_ISSUER,
        "iat": now,
        "exp": expires_at,
    }
    token = jwt.encode(claims, get_jwt_secret(), algorithm=JWT_ALGORITHM)
    return token, lifetime_minutes * 60


def decode_access_token(token: str, *, verify_expiry: bool = True) -> dict:
    """Validate an access token and return its claims."""
    claims = jwt.decode(
        token,
        get_jwt_secret(),
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        options={"require": ["sub", "type", "iss", "iat", "exp"], "verify_exp": verify_expiry},
    )
    if claims.get("type") != "access":
        raise jwt.InvalidTokenError("Unsupported token type")
    return claims
