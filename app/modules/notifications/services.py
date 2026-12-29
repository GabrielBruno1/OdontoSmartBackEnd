from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.common.audit import record_audit
from app.modules.notifications.models import Notification, NotificationEvent, WhatsAppIntegration
from app.modules.notifications.repositories import (
    add_integration,
    get_integration,
    get_notification,
    list_events,
    list_notifications as repository_list_notifications,
)


def list_notifications(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
    appointment_id: UUID | None,
    offset: int,
    limit: int,
) -> list[Notification]:
    return repository_list_notifications(
        db, clinic_id, status_filter, appointment_id, offset, limit
    )


def list_notification_events(
    db: Session,
    clinic_id: UUID,
    notification_id: UUID,
) -> list[NotificationEvent]:
    if get_notification(db, clinic_id, notification_id) is None:
        raise HTTPException(status_code=404, detail="Notificação não encontrada.")
    return list_events(db, notification_id)


def get_whatsapp_integration(
    db: Session,
    clinic_id: UUID,
) -> WhatsAppIntegration | None:
    return get_integration(db, clinic_id)


def save_whatsapp_integration(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> WhatsAppIntegration:
    integration = get_integration(db, clinic_id)
    if integration is None:
        integration = WhatsAppIntegration(clinic_id=clinic_id, **values)
        add_integration(db, integration)
    else:
        for key, value in values.items():
            setattr(integration, key, value)
    record_audit(
        db,
        clinic_id,
        account_id,
        "whatsapp_integration.updated",
        "whatsapp_integrations",
        integration.id,
    )
    return integration
