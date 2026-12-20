from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class MemoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    memory_id: UUID
    capsule_id: str
    contributor_id: str
    caption: str | None
    image_key: str
    image_url: str
    created_at: datetime