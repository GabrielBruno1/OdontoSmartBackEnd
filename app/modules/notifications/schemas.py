from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class WhatsAppIntegrationInput(BaseModel):
    provider: str = Field(min_length=1, max_length=50)
    external_account_id: str | None = Field(default=None, max_length=150)
    phone_number: str | None = Field(default=None, max_length=20)
    status: str = Field(default="disconnected", pattern="^(connected|disconnected)$")
    credentials_reference: str | None = Field(
        default=None,
        description="Identificador do segredo em um cofre externo; nunca envie o segredo puro.",
    )

    @field_validator("credentials_reference")
    @classmethod
    def validate_credentials_reference(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(
            ("secret://", "vault://", "arn:aws:secretsmanager:", "projects/")
        ):
            raise ValueError("Informe uma referência de cofre, não a credencial em texto puro.")
        return value


class WhatsAppIntegrationRead(WhatsAppIntegrationInput):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    created_at: datetime
    updated_at: datetime


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    appointment_id: UUID
    patient_id: UUID
    type: str
    channel: str
    message: str
    external_message_id: str | None
    status: str
    sent_at: datetime | None
    created_at: datetime


class NotificationEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    notification_id: UUID
    event_type: str
    payload: dict
    created_at: datetime
