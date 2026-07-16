import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CustomerBase(BaseModel):
    phone_number: str = Field(..., pattern=r"^[0-9]{10}$")


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    phone_number: str | None = Field(default=None, pattern=r"^[0-9]{10}$")


class CustomerOut(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tailor_id: uuid.UUID
    created_at: datetime
    updated_at: datetime