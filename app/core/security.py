# =============================================================================
#  Filename: app/core/security.py
#
#  Short Description: Authentication, JWT handling, and password hashing with argon2.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Security module enforcing Argon2id password hashing and JWT token processing."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt
from app.core.config import get_settings
from app.core.logger import logger

_ph: PasswordHasher = PasswordHasher()


def hash_password(password: str) -> str:
    """Hashes a plaintext password using Argon2id.

    Args:
        password: Raw plaintext password string.

    Returns:
        Argon2id encoded hash string.
    """
    return _ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against an Argon2id hash.

    Args:
        plain_password: The plaintext candidate string.
        hashed_password: The reference Argon2id hash.

    Returns:
        True if verification succeeds, False otherwise.
    """
    try:
        return _ph.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False
    except Exception as exc:
        logger.warning(f"Unexpected error during password verification: {exc}")
        return False


def create_access_token(
    subject: str,
    claims: Optional[Dict[str, Any]] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Creates a signed JSON Web Token (JWT).

    Args:
        subject: The primary subject identifier (e.g. user_id).
        claims: Optional extra claims to pack into payload.
        expires_delta: Optional custom duration before expiration.

    Returns:
        Encoded and signed JWT string.
    """
    settings = get_settings()
    now_utc = datetime.now(timezone.utc)
    duration = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    expire_time = now_utc + duration

    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": int(now_utc.timestamp()),
        "exp": int(expire_time.timestamp()),
    }
    if claims:
        payload.update(claims)

    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decodes and validates a JSON Web Token.

    Args:
        token: The signed JWT string.

    Returns:
        Payload dictionary if valid, None if expired or invalid signature.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError as err:
        logger.debug(f"JWT decode failure: {err}")
        return None
