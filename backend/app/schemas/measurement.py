import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class MeasurementBase(BaseModel):
    chest: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    waist: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    hip: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    shoulder: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    sleeve: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    neck: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    length: Decimal | None = Field(default=None, gt=0, max_digits=5, decimal_places=2)
    notes: str | None = Field(default=None, max_length=2000)


class MeasurementCreate(MeasurementBase):
    pass


class MeasurementOut(MeasurementBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    family_member_id: uuid.UUID
    created_at: datetime