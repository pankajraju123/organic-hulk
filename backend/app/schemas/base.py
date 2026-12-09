from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Base for all API schemas (SOT §5.3): strict types, unknown fields rejected."""

    model_config = ConfigDict(strict=True, extra="forbid")
