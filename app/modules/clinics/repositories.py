from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.clinics.models import Clinics


def get_clinic(db: Session, clinic_id: UUID) -> Clinics | None:
    return db.query(Clinics).filter(Clinics.id == clinic_id).first()
