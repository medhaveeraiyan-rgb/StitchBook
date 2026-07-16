import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OrderImageBase(BaseModel):
    image_url: str = Field(..., max_length=500)
    public_id: str = Field(..., max_length=255)


class OrderImageCreate(OrderImageBase):
    pass


class OrderImageOut(OrderImageBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_id: uuid.UUID
    uploaded_at: datetime