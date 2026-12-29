from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.procedures.models import Procedure


def list_procedures(
    db: Session,
    clinic_id: UUID,
    status_filter: str | None,
) -> list[Procedure]:
    query = db.query(Procedure).filter(Procedure.clinic_id == clinic_id)
    if status_filter:
        query = query.filter(Procedure.status == status_filter)
    return query.order_by(Procedure.name).all()


def get_procedure(
    db: Session,
    clinic_id: UUID,
    procedure_id: UUID,
) -> Procedure | None:
    return (
        db.query(Procedure)
        .filter(
            Procedure.id == procedure_id,
            Procedure.clinic_id == clinic_id,
        )
        .first()
    )


def add_procedure(db: Session, procedure: Procedure) -> None:
    db.add(procedure)
    db.flush()
