from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.clinics.models import Clinics
from app.modules.clinics.repositories import get_clinic
from app.modules.common.audit import record_audit


def get_clinic_for_user(db: Session, clinic_id: UUID) -> Clinics:
    clinic = get_clinic(db, clinic_id)
    if clinic is None:
        raise HTTPException(status_code=404, detail="Clínica não encontrada.")
    return clinic


def update_clinic(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    changes: dict,
) -> Clinics:
    clinic = get_clinic_for_user(db, clinic_id)
    if changes.get("name") is None and "name" in changes:
        raise HTTPException(status_code=422, detail="O nome da clínica é obrigatório.")
    for key, value in changes.items():
        setattr(clinic, key, value)
    record_audit(db, clinic_id, account_id, "clinic.updated", "clinics", clinic.id)
    return clinic
