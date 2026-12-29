from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.modules.plans import services
from app.modules.plans.schemas import PlanRead

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.get("/", response_model=list[PlanRead])
def list_plans(db: Session = Depends(get_db)):
    return services.list_plans(db)