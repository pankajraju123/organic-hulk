"""Application settings, loaded from environment variables (and the repo-root .env, if present)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_REPO_ROOT_ENV = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_REPO_ROOT_ENV,
        env_file_encoding="utf-8",
        extra="ignore",  # .env also holds compose-only vars (POSTGRES_*, REDIS_PASSWORD)
    )

    environment: Literal["local", "test", "staging", "production"] = "local"
    database_url: PostgresDsn  # e.g. postgresql+asyncpg://user:pass@localhost:5432/db
    redis_url: RedisDsn  # e.g. redis://:pass@localhost:6379/0
    default_currency: Literal["INR"] = "INR"  # SOT §3: INR confirmed, amounts in paise
    health_check_timeout_seconds: float = Field(default=2.0, gt=0, le=10)

    # GST / delivery (SOT §3). Seller state is PENDING: checkout must refuse orders until set.
    seller_state_code: str | None = Field(default=None, pattern=r"^[0-9]{2}$")  # e.g. "29"
    free_delivery_threshold_amount: int = Field(default=49_900, ge=0)  # ₹499, confirmed
    delivery_charge_amount: int = Field(default=4_900, ge=0)  # ₹49 GST-incl., confirmed

    # Auth: mobile OTP (SOT §4 "Auth").
    jwt_secret: SecretStr = Field(min_length=32)
    access_token_ttl_seconds: int = Field(default=900, ge=60, le=3600)  # 15 min
    refresh_token_ttl_days: int = Field(default=30, ge=1, le=180)
    otp_ttl_seconds: int = Field(default=300, ge=60, le=900)
    otp_resend_cooldown_seconds: int = Field(default=30, ge=0, le=300)
    otp_max_sends_per_hour: int = Field(default=5, ge=1, le=20)
    otp_max_attempts: int = Field(default=5, ge=1, le=10)
    sms_provider: Literal["console"] = "console"  # MSG91 added once DLT template + keys exist

    @model_validator(mode="after")
    def _safe_for_deployed_envs(self) -> "Settings":
        if self.environment in ("staging", "production"):
            if self.sms_provider == "console":
                raise ValueError("SMS_PROVIDER=console only allowed in local/test")
            if self.jwt_secret.get_secret_value().startswith("change-me"):
                raise ValueError("JWT_SECRET is still the .env.example placeholder")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # required values come from the environment
