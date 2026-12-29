
from sqlalchemy.dialects.postgresql import UUID
from app.infrastructure.database.base import Base

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Float,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship


class Plano(Base):
    __tablename__ = "plano"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=func.gen_random_uuid(),
    )



    name = Column(
        String(255),
        nullable=False,
    )

    description = Column(
        Text,
        nullable=True,
    )

    monthlyPrice = Column(
        Float,
        nullable=False,
    )

    annualMonthlyPrice = Column(
        Float,
        nullable=False,
    )

    features = relationship(
        "Features",
        back_populates="plan",
        cascade="all, delete-orphan",
    )

    feature = Column(
        Boolean,
        nullable=True,
    )
    accounts = relationship("Accounts", back_populates="plano")

    @property
    def feature_names(self) -> list[str]:
        return [item.feature for item in self.features]


class Features(Base):
    __tablename__ = "features"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=func.gen_random_uuid(),
    )



    feature = Column(
        String(255),
        nullable=False,
    )

    plan_id = Column(
        UUID(as_uuid=True),
        ForeignKey("plano.id", ondelete="CASCADE"),
        nullable=False,
    )

    plan = relationship("Plano", back_populates="features")



