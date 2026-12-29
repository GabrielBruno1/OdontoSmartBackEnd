from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProcedureInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    duration_minutes: int = Field(gt=0)
    status: str = Field(default="active", pattern="^(active|inactive)$")


class ProcedureUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    duration_minutes: int | None = Field(default=None, gt=0)
    status: str | None = Field(default=None, pattern="^(active|inactive)$")


class ProcedureRead(ProcedureInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    created_at: datetime
    updated_at: datetime
