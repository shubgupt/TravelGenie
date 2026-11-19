# =============================================================================
#  Filename: tests/test_security.py
#
#  Short Description: Unit tests for Argon2id hashing and JWT token processing.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Security module verification tests."""

from datetime import timedelta

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_argon2_password_hashing() -> None:
    """Verifies that Argon2id produces valid verifiable hashes and rejects mismatches."""
    password = "SuperSecretPassword123!"
    hashed = hash_password(password)

    assert hashed.startswith("$argon2id$")
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


def test_jwt_creation_and_decoding() -> None:
    """Verifies JWT issuance and accurate payload decoding."""
    user_id = "user_test_999"
    token = create_access_token(
        subject=user_id,
        claims={"role": "traveler"},
        expires_delta=timedelta(minutes=15),
    )

    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == user_id
    assert payload["role"] == "traveler"


def test_jwt_invalid_token() -> None:
    """Verifies that malformed or tampered tokens return None."""
    assert decode_access_token("not.a.valid.jwt.token") is None
