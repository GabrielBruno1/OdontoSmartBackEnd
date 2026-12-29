from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.infrastructure.database.base import Base


class ClinicSettings(Base):
    __tablename__ = "clinic_settings"
    __table_args__ = (
        CheckConstraint(
            "reminder_hours_before > 0",
            name="chk_settings_reminder_hours",
        ),
        CheckConstraint(
            "default_appointment_duration > 0",
            name="chk_settings_default_duration",
        ),
        UniqueConstraint("clinic_id", name="uq_clinic_settings_clinic"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    reminder_enabled = Column(Boolean, nullable=False, server_default="true")
    reminder_hours_before = Column(Integer, nullable=False, server_default="24")
    confirmation_enabled = Column(Boolean, nullable=False, server_default="true")
    default_appointment_duration = Column(Integer, nullable=False, server_default="30")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class MessageTemplate(Base):
    __tablename__ = "message_templates"
    __table_args__ = (
        UniqueConstraint("clinic_id", "type", name="uq_message_templates_clinic_type"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    type = Column(String(40), nullable=False)
    content = Column(Text, nullable=False)
    is_active = Column(Boolean, nullable=False, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
