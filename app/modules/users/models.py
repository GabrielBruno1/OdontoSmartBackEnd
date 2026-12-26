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
    func,
)
from sqlalchemy.orm import relationship




class Accounts(Base):
    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint(
            "plan IN ('Starter', 'Pro', 'Enterprise')",
            name="chk_accounts_plan",
        ),
        Index("idx_accounts_created_at", "created_at"),
        Index("idx_accounts_plan", "plan"),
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


    email = Column(
        CITEXT,
        nullable=False,
        unique=True,
    )


    hashed_password = Column(
        Text,
        nullable=False,
    )


    plan = Column(
        Text,
        nullable=False,
    )



    email_verified = Column(
        Boolean(False),
        nullable=True,
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    created_at = Column(
        DateTime(timezone=False),
        nullable=False,
        server_default=func.now(),
    )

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






