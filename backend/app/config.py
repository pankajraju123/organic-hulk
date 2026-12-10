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
    # Browser origins allowed by CORS. Empty = local/test default (the Next.js dev server
    # on :3000); staging/production get none unless set. JSON list in the env var.
    cors_allow_origins: list[str] = Field(default_factory=list)

    # GST / delivery (SOT §3). Seller state 02 = Himachal Pradesh; checkout refuses if unset.
    seller_state_code: str | None = Field(default=None, pattern=r"^[0-9]{2}$")  # e.g. "29"
    free_delivery_threshold_amount: int = Field(default=49_900, ge=0)  # ₹499, confirmed
    delivery_charge_amount: int = Field(default=4_900, ge=0)  # ₹49 GST-incl., confirmed
    # Cart/order line cap (owner: "5 or 10"). DB CHECK backstops at 10.
    max_quantity_per_item: int = Field(default=10, ge=1, le=10)

    # Checkout (SOT §4 "Checkout"). PROVISIONAL owner defaults, adjustable later.
    cod_max_order_amount: int = Field(default=200_000, ge=0)  # ₹2,000; COD refused above it
    payment_hold_minutes: int = Field(default=15, ge=5, le=60)  # stock hold for unpaid online
    # How often the API process cancels unpaid online orders past their hold (0 = off).
    order_expiry_sweep_seconds: int = Field(default=60, ge=0, le=3600)
    # simulated = built-in fake gateway (no keys/KYC), local/test only; razorpay = real gateway.
    payment_provider: Literal["simulated", "razorpay"] = "simulated"
    razorpay_key_id: str | None = None
    razorpay_key_secret: SecretStr | None = None
    razorpay_webhook_secret: SecretStr | None = None

    # Auth: email OTP now, SMS OTP later (SOT §4 "Auth").
    jwt_secret: SecretStr = Field(min_length=32)
    access_token_ttl_seconds: int = Field(default=900, ge=60, le=3600)  # 15 min
    refresh_token_ttl_days: int = Field(default=30, ge=1, le=180)
    otp_ttl_seconds: int = Field(default=600, ge=60, le=900)  # email can be slow: 10 min
    otp_resend_cooldown_seconds: int = Field(default=30, ge=0, le=300)
    otp_max_sends_per_hour: int = Field(default=5, ge=1, le=20)
    otp_max_attempts: int = Field(default=5, ge=1, le=10)
    brand_name: str = Field(default="Our store", min_length=1, max_length=60)  # in emails

    # Email delivery: console (log only, local/test) or any SMTP server.
    email_provider: Literal["console", "smtp"] = "console"
    email_from: str | None = None  # e.g. "Store <no-reply@example.com>"
    smtp_host: str | None = None
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_security: Literal["starttls", "ssl", "none"] = "starttls"
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    smtp_timeout_seconds: float = Field(default=10.0, gt=0, le=60)

    # Admin role (SOT §3 users). Emails listed here are admin on sign-in (JSON list in the env).
    admin_emails: list[str] = Field(default_factory=list)
    # First user created while no admin exists becomes admin. None = on in local/test only.
    admin_bootstrap_first_user: bool | None = None

    # SMS delivery is deferred (MSG91 + DLT later). "console" only for local experiments.
    sms_provider: Literal["disabled", "console"] = "disabled"

    @property
    def first_user_admin_enabled(self) -> bool:
        if self.admin_bootstrap_first_user is not None:
            return self.admin_bootstrap_first_user
        return self.environment in ("local", "test")

    @model_validator(mode="after")
    def _validate_delivery_and_secrets(self) -> "Settings":
        self.admin_emails = [e.strip().lower() for e in self.admin_emails if e.strip()]
        if self.email_provider == "smtp" and not (self.smtp_host and self.email_from):
            raise ValueError("EMAIL_PROVIDER=smtp needs SMTP_HOST and EMAIL_FROM")
        if self.payment_provider == "razorpay" and not (
            self.razorpay_key_id and self.razorpay_key_secret and self.razorpay_webhook_secret
        ):
            raise ValueError(
                "PAYMENT_PROVIDER=razorpay needs RAZORPAY_KEY_ID, _SECRET, _WEBHOOK_SECRET"
            )
        if self.environment in ("staging", "production"):
            if self.email_provider == "console":
                raise ValueError("EMAIL_PROVIDER=console only allowed in local/test")
            if self.smtp_security == "none":
                raise ValueError("SMTP_SECURITY=none only allowed in local/test")
            if self.payment_provider == "simulated":
                raise ValueError("PAYMENT_PROVIDER=simulated only allowed in local/test")
            if self.sms_provider == "console":
                raise ValueError("SMS_PROVIDER=console only allowed in local/test")
            if self.jwt_secret.get_secret_value().startswith("change-me"):
                raise ValueError("JWT_SECRET is still the .env.example placeholder")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # required values come from the environment
