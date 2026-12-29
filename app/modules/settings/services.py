from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.common.audit import record_audit
from app.modules.settings.models import ClinicSettings, MessageTemplate
from app.modules.settings.repositories import (
    add_settings,
    add_template,
    get_settings,
    get_template,
    flush_template,
    list_templates as repository_list_templates,
    remove_template,
)


def get_settings_for_clinic(db: Session, clinic_id: UUID) -> ClinicSettings:
    settings = get_settings(db, clinic_id)
    if settings is None:
        raise HTTPException(status_code=404, detail="Configurações ainda não cadastradas.")
    return settings


def save_settings(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> ClinicSettings:
    settings = get_settings(db, clinic_id)
    if settings is None:
        settings = ClinicSettings(clinic_id=clinic_id, **values)
        try:
            add_settings(db, settings)
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="As configurações da clínica foram alteradas simultaneamente.",
            )
    else:
        for key, value in values.items():
            setattr(settings, key, value)
    record_audit(
        db, clinic_id, account_id, "settings.updated", "clinic_settings", settings.id
    )
    return settings


def list_templates(db: Session, clinic_id: UUID) -> list[MessageTemplate]:
    return repository_list_templates(db, clinic_id)


def create_template(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> MessageTemplate:
    template = MessageTemplate(clinic_id=clinic_id, **values)
    try:
        add_template(db, template)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um modelo para esse tipo de mensagem nesta clínica.",
        )
    record_audit(
        db,
        clinic_id,
        account_id,
        "message_template.created",
        "message_templates",
        template.id,
    )
    return template


def update_template(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    template_id: UUID,
    values: dict,
) -> MessageTemplate:
    template = get_template(db, clinic_id, template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Modelo de mensagem não encontrado.")
    for key, value in values.items():
        setattr(template, key, value)
    try:
        flush_template(db)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Já existe um modelo para esse tipo de mensagem nesta clínica.",
        )
    record_audit(
        db,
        clinic_id,
        account_id,
        "message_template.updated",
        "message_templates",
        template.id,
    )
    return template


def delete_template(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    template_id: UUID,
) -> None:
    template = get_template(db, clinic_id, template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Modelo de mensagem não encontrado.")
    record_audit(
        db,
        clinic_id,
        account_id,
        "message_template.deleted",
        "message_templates",
        template.id,
    )
    remove_template(db, template)
