from sqlalchemy.orm import Session

from app.modules.plans.models import Plano
from app.modules.plans.repositories import list_plans as repository_list_plans


def list_plans(db: Session) -> list[Plano]:
    return repository_list_plans(db)
