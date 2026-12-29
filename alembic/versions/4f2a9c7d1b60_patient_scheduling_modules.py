"""Add clinic-scoped patient, scheduling, notification, and audit modules.

Revision ID: 4f2a9c7d1b60
Revises: 9cc2e4ef51c2
Create Date: 2026-12-29
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.infrastructure.database.base import Base
from app.modules.appointments.models import Appointment
from app.modules.audit.models import AuditLog
from app.modules.clinics.models import Clinics
from app.modules.dentists.models import (
    Dentist,
    DentistAvailability,
    DentistBlock,
    Specialty,
)
from app.modules.notifications.models import (
    Notification,
    NotificationEvent,
    WhatsAppIntegration,
)
from app.modules.patients.models import Patient
from app.modules.plans.models import Features, Plano
from app.modules.procedures.models import Procedure
from app.modules.settings.models import ClinicSettings, MessageTemplate
from app.modules.users.models import Accounts, EmailVerifications

# revision identifiers, used by Alembic.
revision: str = "4f2a9c7d1b60"
down_revision: Union[str, Sequence[str], None] = "9cc2e4ef51c2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_EXISTING_TABLES = {"accounts", "email_verifications", "clinics"}


def upgrade() -> None:
    bind = op.get_bind()
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    Base.metadata.tables["clinics"].create(bind, checkfirst=True)

    op.drop_constraint("chk_accounts_plan", "accounts", type_="check")
    op.alter_column(
        "accounts",
        "plan",
        existing_type=sa.Text(),
        nullable=True,
        server_default=None,
    )
    op.add_column("accounts", sa.Column("clinic_id", sa.UUID(), nullable=True))
    op.add_column("accounts", sa.Column("plano_id", sa.UUID(), nullable=True))
    op.add_column(
        "accounts",
        sa.Column("role", sa.String(length=20), server_default="owner", nullable=False),
    )
    op.add_column(
        "accounts",
        sa.Column("status", sa.String(length=20), server_default="active", nullable=False),
    )
    op.add_column(
        "accounts",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=False),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.execute(
        """
        INSERT INTO clinics (id, name, email, timezone, status)
        SELECT id, name, email, 'America/Sao_Paulo', 'active'
        FROM accounts
        """
    )
    op.execute("UPDATE accounts SET clinic_id = id")
    op.alter_column("accounts", "clinic_id", nullable=False)
    op.create_foreign_key(
        "fk_accounts_clinic_id_clinics",
        "accounts",
        "clinics",
        ["clinic_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_unique_constraint(
        "uq_accounts_id_clinic",
        "accounts",
        ["id", "clinic_id"],
    )
    op.create_check_constraint(
        "chk_accounts_role",
        "accounts",
        "role IN ('owner', 'admin', 'receptionist')",
    )
    op.create_check_constraint(
        "chk_accounts_status",
        "accounts",
        "status IN ('active', 'inactive')",
    )
    op.create_index("idx_accounts_updated_at", "accounts", ["updated_at"])
    op.create_index("idx_accounts_clinic_id", "accounts", ["clinic_id"])

    for table in Base.metadata.sorted_tables:
        if table.name not in _EXISTING_TABLES:
            table.create(bind, checkfirst=True)

    op.create_foreign_key(
        "fk_accounts_plano_id_plano",
        "accounts",
        "plano",
        ["plano_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    bind = op.get_bind()
    op.drop_constraint(
        "fk_accounts_plano_id_plano",
        "accounts",
        type_="foreignkey",
    )
    op.drop_column("accounts", "plano_id")
    for table in reversed(Base.metadata.sorted_tables):
        if table.name not in _EXISTING_TABLES:
            table.drop(bind, checkfirst=True)

    op.drop_index("idx_accounts_clinic_id", table_name="accounts")
    op.drop_index("idx_accounts_updated_at", table_name="accounts")
    op.drop_constraint("chk_accounts_status", "accounts", type_="check")
    op.drop_constraint("chk_accounts_role", "accounts", type_="check")
    op.drop_constraint("uq_accounts_id_clinic", "accounts", type_="unique")
    op.drop_constraint("fk_accounts_clinic_id_clinics", "accounts", type_="foreignkey")
    op.drop_column("accounts", "updated_at")
    op.drop_column("accounts", "status")
    op.drop_column("accounts", "role")
    op.drop_column("accounts", "clinic_id")
    op.execute("UPDATE accounts SET plan = 'Starter' WHERE plan IS NULL")
    op.alter_column(
        "accounts",
        "plan",
        existing_type=sa.Text(),
        nullable=False,
        server_default=None,
    )
    op.create_check_constraint(
        "chk_accounts_plan",
        "accounts",
        "plan IN ('Starter', 'Pro', 'Enterprise')",
    )
    Base.metadata.tables["clinics"].drop(bind, checkfirst=True)
