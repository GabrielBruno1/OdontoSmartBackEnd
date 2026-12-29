from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.common.audit import record_audit
from app.modules.patients.models import Patient
from app.modules.patients.repositories import (
    add_patient,
    get_patient,
    list_patients as repository_list_patients,
)


def list_patients(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
    search: str | None,
    offset: int,
    limit: int,
) -> list[Patient]:
    return repository_list_patients(
        db, clinic_id, status_filter, search, offset, limit
    )


def get_patient_for_clinic(
    db: Session,
    clinic_id: UUID,
    patient_id: UUID,
) -> Patient:
    patient = get_patient(db, clinic_id, patient_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente não encontrado.")
    return patient


def create_patient(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> Patient:
    patient = Patient(clinic_id=clinic_id, **values)
    add_patient(db, patient)
    record_audit(db, clinic_id, account_id, "patient.created", "patients", patient.id)
    return patient


def update_patient(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    patient_id: UUID,
    changes: dict,
) -> Patient:
    patient = get_patient_for_clinic(db, clinic_id, patient_id)
    if any(value is None for key, value in changes.items() if key in {"name", "status"}):
        raise HTTPException(status_code=422, detail="Nome e status não podem ser nulos.")
    for key, value in changes.items():
        setattr(patient, key, value)
    record_audit(db, clinic_id, account_id, "patient.updated", "patients", patient.id)
    return patient


def deactivate_patient(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    patient_id: UUID,
) -> None:
    patient = get_patient_for_clinic(db, clinic_id, patient_id)
    patient.status = "inactive"
    record_audit(
        db, clinic_id, account_id, "patient.deactivated", "patients", patient.id
    )
