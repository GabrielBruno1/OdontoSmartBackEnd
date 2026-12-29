from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.common.audit import record_audit
from app.modules.procedures.models import Procedure
from app.modules.procedures.repositories import (
    add_procedure,
    get_procedure,
    list_procedures as repository_list_procedures,
)


def list_procedures(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
) -> list[Procedure]:
    return repository_list_procedures(db, clinic_id, status_filter)


def get_procedure_for_clinic(
    db: Session,
    clinic_id: UUID,
    procedure_id: UUID,
) -> Procedure:
    procedure = get_procedure(db, clinic_id, procedure_id)
    if procedure is None:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado.")
    return procedure


def create_procedure(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> Procedure:
    procedure = Procedure(clinic_id=clinic_id, **values)
    add_procedure(db, procedure)
    record_audit(
        db, clinic_id, account_id, "procedure.created", "procedures", procedure.id
    )
    return procedure


def update_procedure(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    procedure_id: UUID,
    changes: dict,
) -> Procedure:
    procedure = get_procedure_for_clinic(db, clinic_id, procedure_id)
    if any(
        value is None
        for key, value in changes.items()
        if key in {"name", "duration_minutes", "status"}
    ):
        raise HTTPException(
            status_code=422,
            detail="Nome, duração e status não podem ser nulos.",
        )
    for key, value in changes.items():
        setattr(procedure, key, value)
    record_audit(
        db, clinic_id, account_id, "procedure.updated", "procedures", procedure.id
    )
    return procedure


def deactivate_procedure(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    procedure_id: UUID,
) -> None:
    procedure = get_procedure_for_clinic(db, clinic_id, procedure_id)
    procedure.status = "inactive"
    record_audit(
        db,
        clinic_id,
        account_id,
        "procedure.deactivated",
        "procedures",
        procedure.id,
    )
