from typing import Literal

from app.schemas.base import StrictModel


class HealthChecks(StrictModel):
    postgres: Literal["ok"]
    redis: Literal["ok"]


class HealthResponse(StrictModel):
    status: Literal["ok"]
    checks: HealthChecks
