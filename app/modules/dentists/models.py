from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    SmallInteger,
    String,
    Time,
    Table,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.infrastructure.database.base import Base


dentist_specialties = Table(
    "dentist_specialties",
    Base.metadata,
    Column(
        "dentist_id",
        UUID(as_uuid=True),
        ForeignKey("dentists.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "specialty_id",
        UUID(as_uuid=True),
        ForeignKey("specialties.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Dentist(Base):
    __tablename__ = "dentists"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="chk_dentists_status",
        ),
        UniqueConstraint("id", "clinic_id", name="uq_dentists_id_clinic"),
        Index("idx_dentists_clinic_status", "clinic_id", "status"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )
    name = Column(String(150), nullable=False)
    cro = Column(String(30), nullable=False)
    phone = Column(String(20), nullable=True)
    email = Column(String(150), nullable=True)
    status = Column(String(20), nullable=False, server_default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    specialties = relationship(
        "Specialty",
        secondary=dentist_specialties,
        back_populates="dentists",
    )

    @property
    def specialty_ids(self):
        return [specialty.id for specialty in self.specialties]


class Specialty(Base):
    __tablename__ = "specialties"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    dentists = relationship(
        "Dentist",
        secondary=dentist_specialties,
        back_populates="specialties",
    )


class DentistAvailability(Base):
    __tablename__ = "dentist_availabilities"
    __table_args__ = (
        CheckConstraint("weekday BETWEEN 0 AND 6", name="chk_availability_weekday"),
        CheckConstraint("end_time > start_time", name="chk_availability_time_range"),
        Index("idx_availability_dentist_weekday", "dentist_id", "weekday"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    dentist_id = Column(
        UUID(as_uuid=True),
        ForeignKey("dentists.id", ondelete="CASCADE"),
        nullable=False,
    )
    weekday = Column(SmallInteger, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_active = Column(Boolean, nullable=False, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class DentistBlock(Base):
    __tablename__ = "dentist_blocks"
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="chk_dentist_blocks_time_range"),
        Index("idx_dentist_blocks_dentist_start", "dentist_id", "start_at"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    dentist_id = Column(
        UUID(as_uuid=True),
        ForeignKey("dentists.id", ondelete="CASCADE"),
        nullable=False,
    )
    start_at = Column(DateTime(timezone=True), nullable=False)
    end_at = Column(DateTime(timezone=True), nullable=False)
    reason = Column(String(150), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
