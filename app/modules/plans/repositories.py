from sqlalchemy.orm import Session, selectinload

from app.modules.plans.models import Plano


def list_plans(db: Session) -> list[Plano]:
    return (
        db.query(Plano)
        .options(selectinload(Plano.features))
        .order_by(Plano.name)
        .all()
    )
