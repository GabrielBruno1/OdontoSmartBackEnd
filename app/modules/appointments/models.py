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
    text,
)
from sqlalchemy.dialects.postgresql import ExcludeConstraint, UUID

from app.infrastructure.database.base import Base


class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="chk_appointments_time_range"),
        CheckConstraint(
            "status IN ('scheduled', 'pending_confirmation', 'confirmed', "
            "'cancelled', 'completed', 'no_show')",
            name="chk_appointments_status",
        ),
        ForeignKeyConstraint(
            ["created_by", "clinic_id"],
            ["accounts.id", "accounts.clinic_id"],
            ondelete="RESTRICT",
            name="fk_appointments_creator_clinic",
        ),
        UniqueConstraint("id", "clinic_id", name="uq_appointments_id_clinic"),
        ForeignKeyConstraint(
            ["patient_id", "clinic_id"],
            ["patients.id", "patients.clinic_id"],
            ondelete="RESTRICT",
            name="fk_appointments_patient_clinic",
        ),
        ForeignKeyConstraint(
            ["dentist_id", "clinic_id"],
            ["dentists.id", "dentists.clinic_id"],
            ondelete="RESTRICT",
            name="fk_appointments_dentist_clinic",
        ),
        ForeignKeyConstraint(
            ["procedure_id", "clinic_id"],
            ["procedures.id", "procedures.clinic_id"],
            ondelete="RESTRICT",
            name="fk_appointments_procedure_clinic",
        ),
        ExcludeConstraint(
            ("dentist_id", "="),
            (text("tstzrange(start_at, end_at, '[)')"), "&&"),
            where=text("status <> 'cancelled'"),
            name="ex_appointments_dentist_time",
        ),
        Index("idx_appointments_clinic_start", "clinic_id", "start_at"),
        Index("idx_appointments_dentist_start", "dentist_id", "start_at"),
        Index("idx_appointments_patient", "patient_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    patient_id = Column(UUID(as_uuid=True), nullable=False)
    dentist_id = Column(UUID(as_uuid=True), nullable=False)
    procedure_id = Column(UUID(as_uuid=True), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    start_at = Column(DateTime(timezone=True), nullable=False)
    end_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(30), nullable=False, server_default="scheduled")
    notes = Column(Text, nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
