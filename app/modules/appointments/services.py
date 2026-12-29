from datetime import datetime, timezone
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.appointments.models import Appointment
from app.modules.appointments.repositories import (
    add_appointment,
    find_availability,
    find_overlapping_block,
    flush_appointment,
    get_active_dentist,
    get_active_patient,
    get_active_procedure,
    get_appointment,
    get_clinic,
    list_appointments as repository_list_appointments,
)
from app.modules.common.audit import record_audit


def _require_aware_range(start_at: datetime, end_at: datetime) -> None:
    if (
        start_at.tzinfo is None
        or start_at.utcoffset() is None
        or end_at.tzinfo is None
        or end_at.utcoffset() is None
    ):
        raise HTTPException(
            status_code=422,
            detail="Os horários devem incluir o fuso horário.",
        )
    if end_at <= start_at:
        raise HTTPException(status_code=422, detail="O fim deve ser posterior ao início.")


def _validate_schedule(
    db: Session,
    clinic_id: UUID,
    patient_id: UUID,
    dentist_id: UUID,
    procedure_id: UUID,
    start_at: datetime,
    end_at: datetime,
) -> None:
    _require_aware_range(start_at, end_at)
    if get_active_patient(db, clinic_id, patient_id) is None:
        raise HTTPException(status_code=422, detail="Paciente inexistente ou inativo nesta clínica.")
    if get_active_dentist(db, clinic_id, dentist_id) is None:
        raise HTTPException(status_code=422, detail="Dentista inexistente ou inativo nesta clínica.")
    procedure = get_active_procedure(db, clinic_id, procedure_id)
    if procedure is None:
        raise HTTPException(
            status_code=422,
            detail="Procedimento inexistente ou inativo nesta clínica.",
        )
    if (end_at - start_at).total_seconds() != procedure.duration_minutes * 60:
        raise HTTPException(
            status_code=422,
            detail="A duração do agendamento deve corresponder ao procedimento.",
        )

    clinic = get_clinic(db, clinic_id)
    if clinic is None:
        raise HTTPException(status_code=404, detail="Clínica não encontrada.")
    try:
        clinic_zone = ZoneInfo(clinic.timezone)
    except ZoneInfoNotFoundError:
        raise HTTPException(status_code=500, detail="Fuso horário inválido na configuração da clínica.")

    local_start = start_at.astimezone(clinic_zone)
    local_end = end_at.astimezone(clinic_zone)
    if local_start.date() != local_end.date():
        raise HTTPException(
            status_code=422,
            detail="O agendamento deve terminar no mesmo dia em que começa.",
        )
    weekday = (local_start.weekday() + 1) % 7
    availability = find_availability(
        db,
        dentist_id,
        weekday,
        local_start.time().replace(tzinfo=None),
        local_end.time().replace(tzinfo=None),
    )
    if availability is None:
        raise HTTPException(status_code=422, detail="O dentista não está disponível nesse horário.")
    if find_overlapping_block(
        db,
        dentist_id,
        start_at.astimezone(timezone.utc),
        end_at.astimezone(timezone.utc),
    ):
        raise HTTPException(status_code=409, detail="O horário coincide com um bloqueio.")


def list_appointments(
    db: Session,
    clinic_id: UUID,
    from_at: datetime | None,
    to_at: datetime | None,
    offset: int,
    limit: int,
) -> list[Appointment]:
    if from_at is not None and (from_at.tzinfo is None or from_at.utcoffset() is None):
        raise HTTPException(status_code=422, detail="from_at deve incluir o fuso horário.")
    if to_at is not None and (to_at.tzinfo is None or to_at.utcoffset() is None):
        raise HTTPException(status_code=422, detail="to_at deve incluir o fuso horário.")
    if from_at is not None and to_at is not None and to_at <= from_at:
        raise HTTPException(status_code=422, detail="to_at deve ser posterior a from_at.")
    return repository_list_appointments(db, clinic_id, from_at, to_at, offset, limit)


def get_appointment_for_clinic(
    db: Session,
    clinic_id: UUID,
    appointment_id: UUID,
) -> Appointment:
    appointment = get_appointment(db, clinic_id, appointment_id)
    if appointment is None:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado.")
    return appointment


def create_appointment(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    data: dict,
) -> Appointment:
    if data["status"] == "cancelled":
        raise HTTPException(
            status_code=422,
            detail="Crie o agendamento ativo e cancele-o em seguida, se necessário.",
        )
    _validate_schedule(
        db,
        clinic_id,
        data["patient_id"],
        data["dentist_id"],
        data["procedure_id"],
        data["start_at"],
        data["end_at"],
    )
    appointment = Appointment(clinic_id=clinic_id, created_by=account_id, **data)
    try:
        add_appointment(db, appointment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="O dentista já possui um agendamento nesse intervalo.",
        )
    record_audit(
        db, clinic_id, account_id, "appointment.created", "appointments", appointment.id
    )
    return appointment


def update_appointment(
    db: Session,
    clinic_id: UUID,
    account_id: UUID,
    appointment_id: UUID,
    changes: dict,
) -> Appointment:
    appointment = get_appointment_for_clinic(db, clinic_id, appointment_id)
    if any(
        value is None
        for key, value in changes.items()
        if key in {
            "patient_id",
            "dentist_id",
            "procedure_id",
            "start_at",
            "end_at",
            "status",
        }
    ):
        raise HTTPException(
            status_code=422,
            detail="Os campos principais do agendamento não podem ser nulos.",
        )
    if changes.get("status", appointment.status) != "cancelled":
        _validate_schedule(
            db,
            clinic_id,
            changes.get("patient_id", appointment.patient_id),
            changes.get("dentist_id", appointment.dentist_id),
            changes.get("procedure_id", appointment.procedure_id),
            changes.get("start_at", appointment.start_at),
            changes.get("end_at", appointment.end_at),
        )
    for key, value in changes.items():
        setattr(appointment, key, value)
    try:
        flush_appointment(db)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="O dentista já possui um agendamento nesse intervalo.",
        )
    record_audit(
        db, clinic_id, account_id, "appointment.updated", "appointments", appointment.id
    )
    return appointment
