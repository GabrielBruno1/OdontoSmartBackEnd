from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.notifications.models import (
    Notification,
    NotificationEvent,
    WhatsAppIntegration,
)


def list_notifications(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
    appointment_id: UUID | None,
    offset: int,
    limit: int,
) -> list[Notification]:
    query = db.query(Notification).filter(Notification.clinic_id == clinic_id)
    if status_filter:
        query = query.filter(Notification.status == status_filter)
    if appointment_id:
        query = query.filter(Notification.appointment_id == appointment_id)
    return query.order_by(Notification.created_at.desc()).offset(offset).limit(limit).all()


def get_notification(db: Session, clinic_id: UUID, notification_id: UUID) -> Notification | None:
    return (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.clinic_id == clinic_id,
        )
        .first()
    )


def list_events(db: Session, notification_id: UUID) -> list[NotificationEvent]:
    return (
        db.query(NotificationEvent)
        .filter(NotificationEvent.notification_id == notification_id)
        .order_by(NotificationEvent.created_at)
        .all()
    )


def get_integration(db: Session, clinic_id: UUID) -> WhatsAppIntegration | None:
    return (
        db.query(WhatsAppIntegration)
        .filter(WhatsAppIntegration.clinic_id == clinic_id)
        .first()
    )


def add_integration(db: Session, integration: WhatsAppIntegration) -> None:
    db.add(integration)
    db.flush()
