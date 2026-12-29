from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.audit.repositories import add_audit_log


def record_audit(
    db: Session,
    clinic_id: UUID,
    user_id: UUID,
    action: str,
    entity: str,
    entity_id: UUID | None,
    metadata: dict[str, Any] | None = None,
) -> None:
    add_audit_log(
        db,
        clinic_id,
        user_id,
        action,
        entity,
        entity_id,
        metadata,
    )
