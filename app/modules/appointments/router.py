from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.appointments import services
from app.modules.appointments.schemas import (
    AppointmentInput,
    AppointmentRead,
    AppointmentUpdate,
)
from app.modules.common.tenant import get_tenant_context

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.get("/", response_model=list[AppointmentRead])
def list_appointments(
    from_at: datetime | None = None,
    to_at: datetime | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_appointments(db, clinic_id, from_at, to_at, offset, limit)


@router.post("/", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def create_appointment(
    data: AppointmentInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_appointment(
        db,
        clinic_id,
        account_id,
        data.model_dump(),
    )


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(
    appointment_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_appointment_for_clinic(db, clinic_id, appointment_id)


@router.patch("/{appointment_id}", response_model=AppointmentRead)
def update_appointment(
    appointment_id: UUID,
    data: AppointmentUpdate,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_appointment(
        db,
        clinic_id,
        account_id,
        appointment_id,
        data.model_dump(exclude_unset=True),
    )
