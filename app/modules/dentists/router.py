from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.common.tenant import get_tenant_context
from app.modules.dentists import services
from app.modules.dentists.schemas import (
    AvailabilityInput,
    AvailabilityRead,
    DentistBlockInput,
    DentistBlockRead,
    DentistInput,
    DentistRead,
    DentistUpdate,
    SpecialtyInput,
    SpecialtyRead,
)

router = APIRouter(prefix="/dentists", tags=["Dentists"])


@router.get("/", response_model=list[DentistRead])
def list_dentists(
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_dentists(db, clinic_id)


@router.post("/", response_model=DentistRead, status_code=status.HTTP_201_CREATED)
def create_dentist(
    data: DentistInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_dentist(
        db,
        clinic_id,
        account_id,
        data.model_dump(),
    )


@router.get("/specialties", response_model=list[SpecialtyRead])
def list_specialties(db: Session = Depends(get_db)):
    return services.list_specialties(db)


@router.post(
    "/specialties",
    response_model=SpecialtyRead,
    status_code=status.HTTP_201_CREATED,
)
def create_specialty(
    data: SpecialtyInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    return services.create_specialty(db, data.name)


@router.get("/{dentist_id}", response_model=DentistRead)
def get_dentist(
    dentist_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_dentist_for_clinic(db, clinic_id, dentist_id)


@router.patch("/{dentist_id}", response_model=DentistRead)
def update_dentist(
    dentist_id: UUID,
    data: DentistUpdate,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_dentist(
        db,
        clinic_id,
        account_id,
        dentist_id,
        data.model_dump(exclude_unset=True),
    )


@router.delete("/{dentist_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_dentist(
    dentist_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    services.deactivate_dentist(db, clinic_id, account_id, dentist_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{dentist_id}/availabilities", response_model=list[AvailabilityRead])
def list_availabilities(
    dentist_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_availabilities(db, clinic_id, dentist_id)


@router.post(
    "/{dentist_id}/availabilities",
    response_model=AvailabilityRead,
    status_code=status.HTTP_201_CREATED,
)
def create_availability(
    dentist_id: UUID,
    data: AvailabilityInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_availability(
        db,
        clinic_id,
        account_id,
        dentist_id,
        data.model_dump(),
    )


@router.delete(
    "/{dentist_id}/availabilities/{availability_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def deactivate_availability(
    dentist_id: UUID,
    availability_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    services.deactivate_availability(db, clinic_id, dentist_id, availability_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{dentist_id}/blocks", response_model=list[DentistBlockRead])
def list_blocks(
    dentist_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_blocks(db, clinic_id, dentist_id)


@router.post(
    "/{dentist_id}/blocks",
    response_model=DentistBlockRead,
    status_code=status.HTTP_201_CREATED,
)
def create_block(
    dentist_id: UUID,
    data: DentistBlockInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_block(
        db,
        clinic_id,
        account_id,
        dentist_id,
        data.model_dump(),
    )


@router.delete(
    "/{dentist_id}/blocks/{block_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_block(
    dentist_id: UUID,
    block_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    services.delete_block(db, clinic_id, dentist_id, block_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
