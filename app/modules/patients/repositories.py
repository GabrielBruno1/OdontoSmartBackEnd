from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.patients.models import Patient


def list_patients(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
    search: str | None,
    offset: int,
    limit: int,
) -> list[Patient]:
    query = db.query(Patient).filter(Patient.clinic_id == clinic_id)
    if status_filter:
        query = query.filter(Patient.status == status_filter)
    if search:
        query = query.filter(Patient.name.ilike(f"%{search}%"))
    return query.order_by(Patient.name).offset(offset).limit(limit).all()


def get_patient(db: Session, clinic_id: UUID, patient_id: UUID) -> Patient | None:
    return (
        db.query(Patient)
        .filter(Patient.id == patient_id, Patient.clinic_id == clinic_id)
        .first()
    )


def add_patient(db: Session, patient: Patient) -> None:
    db.add(patient)
    db.flush()
