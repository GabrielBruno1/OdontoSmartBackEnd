from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.audit.models import AuditLog


def add_audit_log(
    db: Session,
    clinic_id: UUID,
    user_id: UUID,
    action: str,
    entity: str,
    entity_id: UUID | None,
    metadata: dict[str, Any] | None = None,
) -> None:
    db.add(
        AuditLog(
            clinic_id=clinic_id,
            user_id=user_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            metadata_json=metadata or {},
        )
    )


def list_audit_logs(
    db: Session,
    clinic_id: UUID,
    entity: str | None,
    offset: int,
    limit: int,
) -> list[AuditLog]:
    query = db.query(AuditLog).filter(AuditLog.clinic_id == clinic_id)
    if entity:
        query = query.filter(AuditLog.entity == entity)
    return query.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all()
