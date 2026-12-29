from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    monthlyPrice: float
    annualMonthlyPrice: float
    features: list[str] = Field(validation_alias="feature_names")
