import uuid

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_otp,
    mask_email,
    mask_phone,
    normalize_email,
    normalize_indian_mobile,
    otp_matches,
)

SECRET = "s" * 40


@pytest.mark.parametrize(
    "raw",
    [
        "9876543210",
        "98765 43210",
        "+91 98765-43210",
        "+919876543210",
        "919876543210",
        "09876543210",
    ],
)
def test_normalizes_indian_mobile_formats(raw: str) -> None:
    assert normalize_indian_mobile(raw) == "+919876543210"


@pytest.mark.parametrize(
    "raw",
    ["5876543210", "987654321", "98765432101", "+14155552671", "+92 9876543210", "abcdefghij", ""],
)
def test_rejects_non_indian_mobiles(raw: str) -> None:
    with pytest.raises(ValueError):
        normalize_indian_mobile(raw)


def test_mask_phone_keeps_last_four() -> None:
    assert mask_phone("+919876543210") == "+91******3210"


@pytest.mark.parametrize("raw", ["priya@example.com", "  Priya@Example.COM ", "PRIYA@EXAMPLE.COM"])
def test_normalizes_email(raw: str) -> None:
    assert normalize_email(raw) == "priya@example.com"


@pytest.mark.parametrize(
    "raw", ["", "priya", "priya@", "@example.com", "a@b", "a b@example.com", "x@y@z.com",
            "a" * 250 + "@example.com"],
)  # fmt: skip
def test_rejects_invalid_email(raw: str) -> None:
    with pytest.raises(ValueError):
        normalize_email(raw)


def test_mask_email() -> None:
    assert mask_email("priya@example.com") == "p***@example.com"


def test_otp_hash_is_bound_to_channel_and_destination() -> None:
    stored = hash_otp(SECRET, "email", "priya@example.com", "123456")
    assert stored != "123456"
    assert otp_matches(SECRET, "email", "priya@example.com", "123456", stored)
    assert not otp_matches(SECRET, "email", "other@example.com", "123456", stored)
    assert not otp_matches(SECRET, "sms", "priya@example.com", "123456", stored)
    assert not otp_matches(SECRET, "email", "priya@example.com", "123457", stored)


def test_access_token_round_trip() -> None:
    user_id = uuid.uuid4()
    assert decode_access_token(SECRET, create_access_token(SECRET, user_id, 60)) == user_id


def test_access_token_rejects_tampering_expiry_and_wrong_type() -> None:
    token = create_access_token(SECRET, uuid.uuid4(), 60)
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("t" * 40, token)  # wrong key
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(SECRET, create_access_token(SECRET, uuid.uuid4(), -1))
    other = jwt.encode(
        {"iss": "product-selling-api", "sub": str(uuid.uuid4()), "typ": "refresh",
         "iat": 0, "exp": 2**40},
        SECRET,
        algorithm="HS256",
    )  # fmt: skip
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(SECRET, other)
    none_alg = jwt.encode({"sub": "x"}, key=None, algorithm="none")
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(SECRET, none_alg)
