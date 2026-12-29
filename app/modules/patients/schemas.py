from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PatientInput(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    cpf: str | None = Field(default=None, max_length=14)
    birth_date: date | None = None
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    notes: str | None = None
    status: str = Field(default="active", pattern="^(active|inactive)$")


class PatientUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    cpf: str | None = Field(default=None, max_length=14)
    birth_date: date | None = None
    phone: str | None = Field(default=None, max_length=20)
    email: EmailStr | None = None
    notes: str | None = None
    status: str | None = Field(default=None, pattern="^(active|inactive)$")


class PatientRead(PatientInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    created_at: datetime
    updated_at: datetime
