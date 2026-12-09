import uuid

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_otp,
    mask_phone,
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


def test_otp_hash_is_bound_to_phone() -> None:
    stored = hash_otp(SECRET, "+919876543210", "123456")
    assert stored != "123456"
    assert otp_matches(SECRET, "+919876543210", "123456", stored)
    assert not otp_matches(SECRET, "+919876543211", "123456", stored)  # other phone
    assert not otp_matches(SECRET, "+919876543210", "123457", stored)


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
