from datetime import datetime
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.common.audit import record_audit
from app.modules.dentists.models import (
    Dentist,
    DentistAvailability,
    DentistBlock,
    Specialty,
)
from app.modules.dentists.repositories import (
    add_availability,
    add_block,
    add_dentist,
    add_specialty,
    find_appointments_in_range,
    get_availability,
    get_block,
    get_dentist,
    get_specialties,
    list_availabilities as repository_list_availabilities,
    list_blocks as repository_list_blocks,
    list_dentists as repository_list_dentists,
    list_specialties as repository_list_specialties,
    remove_block,
)


def get_dentist_for_clinic(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
) -> Dentist:
    dentist = get_dentist(db, clinic_id, dentist_id)
    if dentist is None:
        raise HTTPException(status_code=404, detail="Dentista não encontrado.")
    return dentist


def _validate_specialties(db: Session, specialty_ids: list[UUID]) -> list[Specialty]:
    specialties = get_specialties(db, specialty_ids)
    if len(specialties) != len(set(specialty_ids)):
        raise HTTPException(status_code=422, detail="Uma ou mais especialidades não existem.")
    return specialties


def _require_aware_range(start_at: datetime, end_at: datetime) -> None:
    if (
        start_at.tzinfo is None
        or start_at.utcoffset() is None
        or end_at.tzinfo is None
        or end_at.utcoffset() is None
    ):
        raise HTTPException(status_code=422, detail="Os horários devem incluir o fuso horário.")
    if end_at <= start_at:
        raise HTTPException(status_code=422, detail="O fim deve ser posterior ao início.")


def list_dentists(db: Session, clinic_id: UUID) -> list[Dentist]:
    return repository_list_dentists(db, clinic_id)


def create_dentist(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    values: dict,
) -> Dentist:
    specialty_ids = values.pop("specialty_ids")
    dentist = Dentist(clinic_id=clinic_id, **values)
    dentist.specialties = _validate_specialties(db, specialty_ids)
    add_dentist(db, dentist)
    record_audit(db, clinic_id, account_id, "dentist.created", "dentists", dentist.id)
    return dentist


def list_specialties(db: Session) -> list[Specialty]:
    return repository_list_specialties(db)


def create_specialty(db: Session, name: str) -> Specialty:
    specialty = Specialty(name=name.strip())
    try:
        add_specialty(db, specialty)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Essa especialidade já está cadastrada.")
    return specialty


def update_dentist(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    dentist_id: UUID,
    changes: dict,
) -> Dentist:
    dentist = get_dentist_for_clinic(db, clinic_id, dentist_id)
    specialty_ids = changes.pop("specialty_ids", None)
    for key, value in changes.items():
        if value is None and key in {"name", "cro", "status"}:
            raise HTTPException(status_code=422, detail=f"O campo {key} não pode ser nulo.")
        setattr(dentist, key, value)
    if specialty_ids is not None:
        dentist.specialties = _validate_specialties(db, specialty_ids)
    record_audit(db, clinic_id, account_id, "dentist.updated", "dentists", dentist.id)
    return dentist


def deactivate_dentist(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    dentist_id: UUID,
) -> None:
    dentist = get_dentist_for_clinic(db, clinic_id, dentist_id)
    dentist.status = "inactive"
    record_audit(
        db, clinic_id, account_id, "dentist.deactivated", "dentists", dentist.id
    )


def list_availabilities(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
) -> list[DentistAvailability]:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    return repository_list_availabilities(db, dentist_id)


def create_availability(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    dentist_id: UUID,
    values: dict,
) -> DentistAvailability:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    if values["end_time"] <= values["start_time"]:
        raise HTTPException(status_code=422, detail="O fim deve ser posterior ao início.")
    availability = DentistAvailability(dentist_id=dentist_id, **values)
    add_availability(db, availability)
    record_audit(
        db,
        clinic_id,
        account_id,
        "dentist.availability_created",
        "dentist_availabilities",
        availability.id,
    )
    return availability


def deactivate_availability(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
    availability_id: UUID,
) -> None:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    availability = get_availability(db, dentist_id, availability_id)
    if availability is None:
        raise HTTPException(status_code=404, detail="Disponibilidade não encontrada.")
    availability.is_active = False


def list_blocks(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
) -> list[DentistBlock]:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    return repository_list_blocks(db, dentist_id)


def create_block(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    dentist_id: UUID,
    values: dict,
) -> DentistBlock:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    start_at = values["start_at"]
    end_at = values["end_at"]
    _require_aware_range(start_at, end_at)
    if find_appointments_in_range(db, dentist_id, start_at, end_at):
        raise HTTPException(
            status_code=409,
            detail="O bloqueio coincide com um agendamento existente.",
        )
    block = DentistBlock(dentist_id=dentist_id, **values)
    add_block(db, block)
    record_audit(
        db, clinic_id, account_id, "dentist.block_created", "dentist_blocks", block.id
    )
    return block


def delete_block(
    db: Session,
    clinic_id: UUID,
    dentist_id: UUID,
    block_id: UUID,
) -> None:
    get_dentist_for_clinic(db, clinic_id, dentist_id)
    block = get_block(db, dentist_id, block_id)
    if block is None:
        raise HTTPException(status_code=404, detail="Bloqueio não encontrado.")
    remove_block(db, block)
