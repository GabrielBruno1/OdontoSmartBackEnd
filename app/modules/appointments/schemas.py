from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


AppointmentStatus = Literal[
    "scheduled",
    "pending_confirmation",
    "confirmed",
    "cancelled",
    "completed",
    "no_show",
]


class AppointmentInput(BaseModel):
    patient_id: UUID
    dentist_id: UUID
    procedure_id: UUID
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus = "scheduled"
    notes: str | None = None


class AppointmentUpdate(BaseModel):
    patient_id: UUID | None = None
    dentist_id: UUID | None = None
    procedure_id: UUID | None = None
    start_at: datetime | None = None
    end_at: datetime | None = None
    status: AppointmentStatus | None = None
    notes: str | None = None
    cancellation_reason: str | None = None


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    patient_id: UUID
    dentist_id: UUID
    procedure_id: UUID
    created_by: UUID
    start_at: datetime
    end_at: datetime
    status: AppointmentStatus
    notes: str | None
    cancellation_reason: str | None
    created_at: datetime
    updated_at: datetime
