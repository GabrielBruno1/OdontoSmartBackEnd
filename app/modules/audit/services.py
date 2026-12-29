from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.audit.models import AuditLog
from app.modules.audit.repositories import (
    list_audit_logs as repository_list_audit_logs,
)


def list_audit_logs(
    db: Session,
    clinic_id: UUID,
    entity: str | None,
    offset: int,
    limit: int,
) -> list[AuditLog]:
    return repository_list_audit_logs(db, clinic_id, entity, offset, limit)
