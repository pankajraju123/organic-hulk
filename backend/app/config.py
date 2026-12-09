"""Application settings, loaded from environment variables (and the repo-root .env, if present)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn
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


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # required values come from the environment
