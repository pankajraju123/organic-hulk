"""Tokens, OTP hashing and phone normalisation (SOT §4 "Auth"). No DB or HTTP here."""

import hashlib
import hmac
import re
import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt

JWT_ALGORITHM = "HS256"
JWT_ISSUER = "product-selling-api"
ACCESS_TOKEN_TYPE = "access"

_INDIAN_MOBILE = re.compile(r"^[6-9][0-9]{9}$")


def normalize_indian_mobile(raw: str) -> str:
    """'98765 43210' / '+91-9876543210' / '919876543210' / '09876543210' -> '+919876543210'.

    Raises ValueError for anything that is not a 10-digit Indian mobile number.
    """
    digits = re.sub(r"[\s\-()]", "", raw)
    if digits.startswith("+91"):
        digits = digits[3:]
    elif len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not _INDIAN_MOBILE.fullmatch(digits):
        raise ValueError("must be a 10-digit Indian mobile number starting with 6-9")
    return f"+91{digits}"


def mask_phone(phone: str) -> str:
    """For logs only: '+919876543210' -> '+91******3210'."""
    return f"{phone[:3]}******{phone[-4:]}"


def generate_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(secret: str, phone: str, code: str) -> str:
    """HMAC binds the code to the phone; a DB leak alone cannot reveal or replay codes."""
    return hmac.new(secret.encode(), f"otp:{phone}:{code}".encode(), hashlib.sha256).hexdigest()


def otp_matches(secret: str, phone: str, code: str, stored_hash: str) -> bool:
    return hmac.compare_digest(hash_otp(secret, phone, code), stored_hash)


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_access_token(secret: str, user_id: uuid.UUID, ttl_seconds: int) -> str:
    now = datetime.now(UTC)
    claims = {
        "iss": JWT_ISSUER,
        "sub": str(user_id),
        "typ": ACCESS_TOKEN_TYPE,
        "iat": now,
        "exp": now + timedelta(seconds=ttl_seconds),
    }
    return jwt.encode(claims, secret, algorithm=JWT_ALGORITHM)


def decode_access_token(secret: str, token: str) -> uuid.UUID:
    """Return the user id, or raise jwt.InvalidTokenError (expired, tampered, wrong type...)."""
    claims = jwt.decode(
        token,
        secret,
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        options={"require": ["exp", "iat", "sub", "iss", "typ"]},
    )
    if claims["typ"] != ACCESS_TOKEN_TYPE:
        raise jwt.InvalidTokenError("not an access token")
    try:
        return uuid.UUID(claims["sub"])
    except ValueError as exc:
        raise jwt.InvalidTokenError("bad subject") from exc
