import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderBase(BaseModel):
    garment_type: str = Field(min_length=1, max_length=100)
    due_date: datetime | None = None
    total_amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    notes: str | None = Field(default=None, max_length=2000)


class OrderCreate(OrderBase):
    pass


class OrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(pending|stitching|ready|delivered)$"
    )


class OrderOut(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    family_member_id: uuid.UUID
    measurement_id: uuid.UUID

    status: str

    created_at: datetime
    updated_at: datetime