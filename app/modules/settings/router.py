from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.common.tenant import get_tenant_context
from app.modules.settings import services
from app.modules.settings.schemas import (
    ClinicSettingsInput,
    ClinicSettingsRead,
    MessageTemplateInput,
    MessageTemplateRead,
)

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/", response_model=ClinicSettingsRead)
def get_settings(
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.get_settings_for_clinic(db, clinic_id)


@router.put("/", response_model=ClinicSettingsRead)
def save_settings(
    data: ClinicSettingsInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.save_settings(db, clinic_id, account_id, data.model_dump())


@router.get("/message-templates", response_model=list[MessageTemplateRead])
def list_templates(
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, _ = context
    return services.list_templates(db, clinic_id)


@router.post(
    "/message-templates",
    response_model=MessageTemplateRead,
    status_code=status.HTTP_201_CREATED,
)
def create_template(
    data: MessageTemplateInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.create_template(
        db, clinic_id, account_id, data.model_dump()
    )


@router.put("/message-templates/{template_id}", response_model=MessageTemplateRead)
def update_template(
    template_id: UUID,
    data: MessageTemplateInput,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    return services.update_template(
        db,
        clinic_id,
        account_id,
        template_id,
        data.model_dump(),
    )


@router.delete(
    "/message-templates/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_template(
    template_id: UUID,
    db: Session = Depends(get_db),
    context: tuple[UUID, UUID] = Depends(get_tenant_context),
):
    clinic_id, account_id = context
    services.delete_template(db, clinic_id, account_id, template_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
