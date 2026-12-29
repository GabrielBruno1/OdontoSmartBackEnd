from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.common.tenant import get_tenant_context
from app.modules.procedures import services
from app.modules.procedures.schemas import ProcedureInput, ProcedureRead, ProcedureUpdate

router = APIRouter(prefix="/procedures", tags=["Procedures"])


@router.get("/", response_model=list[ProcedureRead])
def list_procedures(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_procedures(db, clinic_id, status_filter)


@router.post("/", response_model=ProcedureRead, status_code=status.HTTP_201_CREATED)
def create_procedure(
    data: ProcedureInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_procedure(db, clinic_id, account_id, data.model_dump())


@router.get("/{procedure_id}", response_model=ProcedureRead)
def get_procedure(
    procedure_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_procedure_for_clinic(db, clinic_id, procedure_id)


@router.patch("/{procedure_id}", response_model=ProcedureRead)
def update_procedure(
    procedure_id: UUID,
    data: ProcedureUpdate,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_procedure(
        db,
        clinic_id,
        account_id,
        procedure_id,
        data.model_dump(exclude_unset=True),
    )


@router.delete("/{procedure_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_procedure(
    procedure_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    services.deactivate_procedure(db, clinic_id, account_id, procedure_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
