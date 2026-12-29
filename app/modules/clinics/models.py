
from sqlalchemy.dialects.postgresql import UUID
from app.infrastructure.database.base import Base

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Index,
    String,
    func,
)
from sqlalchemy.orm import relationship

class Clinics(Base):
    __tablename__ = "clinics"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="chk_clinics_status",
        ),
        Index("idx_clinics_created_at", "created_at"),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=func.gen_random_uuid(),
    )

    name = Column(
        String(150),
        nullable=False,
    )

    cnpj = Column(
        String(18),
        nullable=True,
    )

    phone = Column(
        String(20),
        nullable=True,
    )

    email = Column(
        String(150),
        nullable=True,
    )

    timezone = Column(
        String(100),
        nullable=False,
        server_default="America/Sao_Paulo",
    )

    status = Column(
        String(20),
        nullable=False,
        server_default="active",
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    accounts = relationship(
        "Accounts",
        back_populates="accounts",
        cascade="all, delete-orphan"
    )
