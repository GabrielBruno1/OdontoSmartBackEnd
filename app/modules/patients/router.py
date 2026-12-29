from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.common.tenant import get_tenant_context
from app.modules.patients import services
from app.modules.patients.schemas import PatientInput, PatientRead, PatientUpdate

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("/", response_model=list[PatientRead])
def list_patients(
    status_filter: str | None = Query(default=None, alias="status"),
    q: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_patients(db, clinic_id, status_filter, q, offset, limit)


@router.post("/", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
def create_patient(
    data: PatientInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_patient(db, clinic_id, account_id, data.model_dump())


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_patient_for_clinic(db, clinic_id, patient_id)


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: UUID,
    data: PatientUpdate,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_patient(
        db,
        clinic_id,
        account_id,
        patient_id,
        data.model_dump(exclude_unset=True),
    )


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_patient(
    patient_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    services.deactivate_patient(db, clinic_id, account_id, patient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
