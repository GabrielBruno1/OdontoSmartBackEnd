from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.common.tenant import get_tenant_context
from app.modules.notifications import services
from app.modules.notifications.schemas import (
    NotificationEventRead,
    NotificationRead,
    WhatsAppIntegrationInput,
    WhatsAppIntegrationRead,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/", response_model=list[NotificationRead])
def list_notifications(
    status_filter: str | None = Query(default=None, alias="status"),
    appointment_id: UUID | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_notifications(
        db,
        clinic_id,
        status_filter,
        appointment_id,
        offset,
        limit,
    )


@router.get("/{notification_id}/events", response_model=list[NotificationEventRead])
def list_notification_events(
    notification_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_notification_events(db, clinic_id, notification_id)


@router.get("/whatsapp", response_model=WhatsAppIntegrationRead | None)
def get_whatsapp_integration(
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_whatsapp_integration(db, clinic_id)


@router.put("/whatsapp", response_model=WhatsAppIntegrationRead)
def save_whatsapp_integration(
    data: WhatsAppIntegrationInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.save_whatsapp_integration(
        db,
        clinic_id,
        account_id,
        data.model_dump(),
    )
