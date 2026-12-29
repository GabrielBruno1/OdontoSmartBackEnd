from sqlalchemy.dialects.postgresql import UUID, CITEXT
from app.infrastructure.database.base import Base

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship


class Accounts(Base):
    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint(
            "role IN ('owner', 'admin', 'receptionist')",
            name="chk_accounts_role",
        ),
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="chk_accounts_status",
        ),
        UniqueConstraint("id", "clinic_id", name="uq_accounts_id_clinic"),
        Index("idx_accounts_created_at", "created_at"),
        Index("idx_accounts_updated_at", "updated_at"),
        Index("idx_accounts_clinic_id", "clinic_id"),
    )



    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=func.gen_random_uuid(),
    )


    clinic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("clinics.id", ondelete="CASCADE"),
        nullable=False,
    )


    name = Column(
        String(150),
        nullable=False,
    )


    email = Column(
        CITEXT,
        nullable=False,
        unique=True,
    )


    hashed_password = Column(
        Text,
        nullable=False,
    )

    plan = Column(Text, nullable=True)

    plano_id = Column(
        UUID(as_uuid=True),
        ForeignKey("plano.id", ondelete="SET NULL"),
        nullable=True,
    )

    role = Column(String(20), nullable=False, server_default="owner")

    status = Column(String(20), nullable=False, server_default="active")

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    email_verified = Column(Boolean, nullable=False, server_default="false")

    created_at = Column(
        DateTime(timezone=False),
        nullable=False,
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=False),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    clinic = relationship("Clinics", back_populates="accounts")
    plano = relationship("Plano", back_populates="accounts")


    # Relação ORM: Permite acessar account.email_verifications (pode retornar vários tokens se houver histórico)
    email_verifications = relationship(
        "EmailVerifications", 
        back_populates="account", 
        cascade="all, delete-orphan"
    )




class EmailVerifications(Base):
    __tablename__ = "email_verifications"
    __table_args__ = (
        Index("idx_email_verifications_user_id", "user_id"),
        Index("idx_email_verifications_token", "token_hash"), # Cuidado: no seu modelo você chamou a coluna de token_hash, ajuste o índice se necessário
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        nullable=False,
        server_default=func.gen_random_uuid(),
    )

    # AQUI ESTÁ A CHAVE ESTRANGEIRA
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
    )

    token_hash = Column(
        String(255),
        nullable=False,
        unique=True,
    )

    codigo_de_verificacao = Column(
        String(8),
        nullable=True
    )

    expires_at = Column(
        DateTime(timezone=False),
        nullable=False,
    )

    used_at = Column(
        DateTime(timezone=False),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=False),
        nullable=False,
        server_default=func.now(),
    )

    # Relação ORM: Permite acessar verification.account para ver a qual conta pertence
    account = relationship("Accounts", back_populates="email_verifications")





