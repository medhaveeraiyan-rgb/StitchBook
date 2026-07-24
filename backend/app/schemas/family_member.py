import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FamilyMemberBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    gender: str | None = Field(default=None, pattern="^(male|female|other)$")
    relation: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None)


class FamilyMemberCreate(FamilyMemberBase):
    customer_id: uuid.UUID


class FamilyMemberUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=100)
    gender: str | None = Field(default=None, pattern="^(male|female|other)$")
    relation: str | None = Field(default=None, max_length=100)
    notes: str | None = Field(default=None)


class FamilyMemberOut(FamilyMemberBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID
    created_at: datetime
    updated_at: datetime