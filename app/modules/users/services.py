from fastapi import HTTPException

from app.core.security import hash_password
from app.modules.users.repositories import (
    PlanNotFoundError,
    create_user as persist_user,
)


def create_user(profile_data, organizacao_data):
    try:
        return persist_user(
            profile_data,
            organizacao_data,
            hash_password(profile_data.password),
        )
    except PlanNotFoundError:
        raise HTTPException(
            status_code=422,
            detail="O plano selecionado não existe.",
        )
