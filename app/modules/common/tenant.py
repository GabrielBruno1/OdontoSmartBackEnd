from uuid import UUID

from fastapi import Depends, HTTPException

from app.core.security import get_current_user


def get_tenant_context(
    current_user: dict = Depends(get_current_user),
) -> tuple[UUID, UUID]:
    try:
        clinic_id = UUID(current_user["clinic_id"])
        account_id = UUID(current_user["account_id"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token sem vínculo válido com uma clínica.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return clinic_id, account_id
