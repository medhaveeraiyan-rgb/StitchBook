import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FamilyMemberBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    gender: str = Field(pattern="^(Male|Female|Other)$")
    age: int | None = Field(default=None, ge=0)


class FamilyMemberCreate(FamilyMemberBase):
    customer_id: uuid.UUID


class FamilyMemberUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    gender: str | None = Field(default=None, pattern="^(Male|Female|Other)$")
    age: int | None = Field(default=None, ge=0)


class FamilyMemberOut(FamilyMemberBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID
    created_at: datetime
    updated_at: datetime