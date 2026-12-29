from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.clinics import services
from app.modules.clinics.schemas import ClinicRead, ClinicUpdate
from app.modules.common.tenant import get_tenant_context

router = APIRouter(prefix="/clinics", tags=["Clinics"])


@router.get("/me", response_model=ClinicRead)
def get_my_clinic(
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_clinic_for_user(db, clinic_id)


@router.patch("/me", response_model=ClinicRead)
def update_my_clinic(
    data: ClinicUpdate,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_clinic(
        db,
        clinic_id,
        account_id,
        data.model_dump(exclude_unset=True),
    )
