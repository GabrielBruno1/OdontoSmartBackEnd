from datetime import datetime, time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class DentistInput(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    cro: str = Field(min_length=1, max_length=30)
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    status: str = Field(default="active", pattern="^(active|inactive)$")
    specialty_ids: list[UUID] = Field(default_factory=list)


class DentistUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    cro: str | None = Field(default=None, max_length=30)
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    status: str | None = Field(default=None, pattern="^(active|inactive)$")
    specialty_ids: list[UUID] | None = None


class DentistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    name: str
    cro: str | None
    phone: str | None
    email: str | None
    status: str
    specialty_ids: list[UUID]
    created_at: datetime
    updated_at: datetime


class SpecialtyInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class SpecialtyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_at: datetime


class AvailabilityInput(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    is_active: bool = True


class AvailabilityRead(AvailabilityInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    dentist_id: UUID
    created_at: datetime


class DentistBlockInput(BaseModel):
    start_at: datetime
    end_at: datetime
    reason: str | None = Field(default=None, max_length=150)


class DentistBlockRead(DentistBlockInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    dentist_id: UUID
    created_at: datetime
