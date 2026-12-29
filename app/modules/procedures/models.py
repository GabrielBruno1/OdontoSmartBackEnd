from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.infrastructure.database.base import Base


class Procedure(Base):
    __tablename__ = "procedures"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="chk_procedures_duration"),
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="chk_procedures_status",
        ),
        UniqueConstraint("id", "clinic_id", name="uq_procedures_id_clinic"),
        Index("idx_procedures_clinic_status", "clinic_id", "status"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    duration_minutes = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, server_default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
