from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ClinicSettingsInput(BaseModel):
    reminder_enabled: bool = True
    reminder_hours_before: int = Field(default=24, gt=0)
    confirmation_enabled: bool = True
    default_appointment_duration: int = Field(default=30, gt=0)


class ClinicSettingsRead(ClinicSettingsInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    created_at: datetime
    updated_at: datetime


class MessageTemplateInput(BaseModel):
    type: str = Field(min_length=1, max_length=40)
    content: str = Field(min_length=1)
    is_active: bool = True


class MessageTemplateRead(MessageTemplateInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    created_at: datetime
    updated_at: datetime
