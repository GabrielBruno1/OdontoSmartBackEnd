from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.appointments.models import Appointment
from app.modules.dentists.models import (
    Dentist,
    DentistAvailability,
    DentistBlock,
    Specialty,
)


def list_dentists(db: Session, clinic_id: UUID) -> list[Dentist]:
    return (
        db.query(Dentist)
        .filter(Dentist.clinic_id == clinic_id)
        .order_by(Dentist.name)
        .all()
    )


def get_dentist(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
) -> Dentist | None:
    return (
        db.query(Dentist)
        .filter(Dentist.id == dentist_id, Dentist.clinic_id == clinic_id)
        .first()
    )


def list_specialties(db: Session) -> list[Specialty]:
    return db.query(Specialty).order_by(Specialty.name).all()


def get_specialties(db: Session, specialty_ids: list[UUID]) -> list[Specialty]:
    if not specialty_ids:
        return []
    return db.query(Specialty).filter(Specialty.id.in_(specialty_ids)).all()


def add_dentist(db: Session, dentist: Dentist) -> None:
    db.add(dentist)
    db.flush()


def add_specialty(db: Session, specialty: Specialty) -> None:
    db.add(specialty)
    db.flush()


def list_availabilities(db: Session, dentist_id: UUID) -> list[DentistAvailability]:
    return (
        db.query(DentistAvailability)
        .filter(DentistAvailability.dentist_id == dentist_id)
        .order_by(DentistAvailability.weekday, DentistAvailability.start_time)
        .all()
    )


def get_availability(
    db: Session,
    dentist_id: UUID,
    availability_id: UUID,
) -> DentistAvailability | None:
    return (
        db.query(DentistAvailability)
        .filter(
            DentistAvailability.id == availability_id,
            DentistAvailability.dentist_id == dentist_id,
        )
        .first()
    )


def add_availability(db: Session, availability: DentistAvailability) -> None:
    db.add(availability)
    db.flush()


def list_blocks(db: Session, dentist_id: UUID) -> list[DentistBlock]:
    return (
        db.query(DentistBlock)
        .filter(DentistBlock.dentist_id == dentist_id)
        .order_by(DentistBlock.start_at)
        .all()
    )


def get_block(
    db: Session,
    dentist_id: UUID,
    block_id: UUID,
) -> DentistBlock | None:
    return (
        db.query(DentistBlock)
        .filter(DentistBlock.id == block_id, DentistBlock.dentist_id == dentist_id)
        .first()
    )


def find_appointments_in_range(
    db: Session,
    dentist_id: UUID,
    start_at,
    end_at,
) -> bool:
    return (
        db.query(Appointment.id)
        .filter(
            Appointment.dentist_id == dentist_id,
            Appointment.status != "cancelled",
            Appointment.start_at < end_at,
            Appointment.end_at > start_at,
        )
        .first()
        is not None
    )


def add_block(db: Session, block: DentistBlock) -> None:
    db.add(block)
    db.flush()


def remove_block(db: Session, block: DentistBlock) -> None:
    db.delete(block)
