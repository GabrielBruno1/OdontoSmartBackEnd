from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.appointments.models import Appointment
from app.modules.clinics.models import Clinics
from app.modules.dentists.models import Dentist, DentistAvailability, DentistBlock
from app.modules.patients.models import Patient
from app.modules.procedures.models import Procedure


def list_appointments(
    db: Session,
    clinic_id: UUID,
    from_at: datetime | None,
    to_at: datetime | None,
    offset: int,
    limit: int,
) -> list[Appointment]:
    query = db.query(Appointment).filter(Appointment.clinic_id == clinic_id)
    if from_at is not None:
        query = query.filter(Appointment.start_at >= from_at)
    if to_at is not None:
        query = query.filter(Appointment.start_at < to_at)
    return query.order_by(Appointment.start_at).offset(offset).limit(limit).all()


def get_appointment(
    db: Session,
    clinic_id: UUID,
    appointment_id: UUID,
) -> Appointment | None:
    return (
        db.query(Appointment)
        .filter(
            Appointment.id == appointment_id,
            Appointment.clinic_id == clinic_id,
        )
        .first()
    )


def get_active_patient(
    db: Session,
    clinic_id: UUID,
    patient_id: UUID,
) -> Patient | None:
    return (
        db.query(Patient)
        .filter(
            Patient.id == patient_id,
            Patient.clinic_id == clinic_id,
            Patient.status == "active",
        )
        .first()
    )


def get_active_dentist(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
) -> Dentist | None:
    return (
        db.query(Dentist)
        .filter(
            Dentist.id == dentist_id,
            Dentist.clinic_id == clinic_id,
            Dentist.status == "active",
        )
        .first()
    )


def get_active_procedure(
    db: Session,
    clinic_id: UUID,
    procedure_id: UUID,
) -> Procedure | None:
    return (
        db.query(Procedure)
        .filter(
            Procedure.id == procedure_id,
            Procedure.clinic_id == clinic_id,
            Procedure.status == "active",
        )
        .first()
    )


def get_clinic(db: Session, clinic_id: UUID) -> Clinics | None:
    return db.query(Clinics).filter(Clinics.id == clinic_id).first()


def find_availability(
    db: Session,
    dentist_id: UUID,
    weekday: int,
    start_time,
    end_time,
) -> DentistAvailability | None:
    return (
        db.query(DentistAvailability)
        .filter(
            DentistAvailability.dentist_id == dentist_id,
            DentistAvailability.weekday == weekday,
            DentistAvailability.is_active.is_(True),
            DentistAvailability.start_time <= start_time,
            DentistAvailability.end_time >= end_time,
        )
        .first()
    )


def find_overlapping_block(
    db: Session,
    dentist_id: UUID,
    start_at: datetime,
    end_at: datetime,
) -> DentistBlock | None:
    return (
        db.query(DentistBlock)
        .filter(
            DentistBlock.dentist_id == dentist_id,
            DentistBlock.start_at < end_at,
            DentistBlock.end_at > start_at,
        )
        .first()
    )


def add_appointment(db: Session, appointment: Appointment) -> None:
    db.add(appointment)
    db.flush()


def flush_appointment(db: Session) -> None:
    db.flush()
