from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.settings.models import ClinicSettings, MessageTemplate


def get_settings(db: Session, clinic_id: UUID) -> ClinicSettings | None:
    return (
        db.query(ClinicSettings)
        .filter(ClinicSettings.clinic_id == clinic_id)
        .first()
    )


def add_settings(db: Session, settings: ClinicSettings) -> None:
    db.add(settings)
    db.flush()


def list_templates(db: Session, clinic_id: UUID) -> list[MessageTemplate]:
    return (
        db.query(MessageTemplate)
        .filter(MessageTemplate.clinic_id == clinic_id)
        .order_by(MessageTemplate.type)
        .all()
    )


def get_template(
    db: Session,
    clinic_id: UUID,
    template_id: UUID,
) -> MessageTemplate | None:
    return (
        db.query(MessageTemplate)
        .filter(
            MessageTemplate.id == template_id,
            MessageTemplate.clinic_id == clinic_id,
        )
        .first()
    )


def add_template(db: Session, template: MessageTemplate) -> None:
    db.add(template)
    db.flush()


def flush_template(db: Session) -> None:
    db.flush()


def remove_template(db: Session, template: MessageTemplate) -> None:
    db.delete(template)
