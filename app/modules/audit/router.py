from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.audit import services
from app.modules.audit.schemas import AuditLogRead
from app.modules.common.tenant import get_tenant_context

router = APIRouter(prefix="/audit-logs", tags=["Audit"])


@router.get("/", response_model=list[AuditLogRead])
def list_audit_logs(
    entity: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_audit_logs(db, clinic_id, entity, offset, limit)
