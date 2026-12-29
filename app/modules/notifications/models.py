from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.infrastructure.database.base import Base


class WhatsAppIntegration(Base):
    __tablename__ = "whatsapp_integrations"
    __table_args__ = (
        CheckConstraint(
            "status IN ('connected', 'disconnected')",
            name="chk_whatsapp_integrations_status",
        ),
        UniqueConstraint("clinic_id", name="uq_whatsapp_integrations_clinic"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    provider = Column(String(50), nullable=False)
    external_account_id = Column(String(150), nullable=True)
    phone_number = Column(String(20), nullable=True)
    status = Column(String(20), nullable=False, server_default="disconnected")
    credentials_reference = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        CheckConstraint(
            "type IN ('appointment_confirmation', 'appointment_reminder', "
            "'appointment_cancellation')",
            name="chk_notifications_type",
        ),
        CheckConstraint(
            "channel IN ('whatsapp')",
            name="chk_notifications_channel",
        ),
        CheckConstraint(
            "status IN ('pending', 'sent', 'delivered', 'read', 'failed')",
            name="chk_notifications_status",
        ),
        ForeignKeyConstraint(
            ["appointment_id", "clinic_id"],
            ["appointments.id", "appointments.clinic_id"],
            ondelete="CASCADE",
            name="fk_notifications_appointment_clinic",
        ),
        ForeignKeyConstraint(
            ["patient_id", "clinic_id"],
            ["patients.id", "patients.clinic_id"],
            ondelete="RESTRICT",
            name="fk_notifications_patient_clinic",
        ),
        Index("idx_notifications_appointment", "appointment_id"),
        Index("idx_notifications_status_created", "clinic_id", "status", "created_at"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    appointment_id = Column(UUID(as_uuid=True), nullable=False)
    patient_id = Column(UUID(as_uuid=True), nullable=False)
    type = Column(String(30), nullable=False)
    channel = Column(String(20), nullable=False, server_default="whatsapp")
    message = Column(Text, nullable=False)
    external_message_id = Column(String(150), nullable=True)
    status = Column(String(30), nullable=False, server_default="pending")
    sent_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class NotificationEvent(Base):
    __tablename__ = "notification_events"
    __table_args__ = (
        Index("idx_notification_events_notification", "notification_id", "created_at"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    notification_id = Column(
        UUID(as_uuid=True),
        ForeignKey("notifications.id", ondelete="CASCADE"),
        nullable=False,
    )
    event_type = Column(String(40), nullable=False)
    payload = Column(JSONB, nullable=False, server_default="{}")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
