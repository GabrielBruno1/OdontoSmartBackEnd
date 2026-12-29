from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    clinic_id: UUID
    user_id: UUID | None
    action: str
    entity: str
    entity_id: UUID | None
    metadata_json: dict[str, Any]
    created_at: datetime
