import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, ConfigDict, Field


class TailorBase(BaseModel):
    shop_name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=15)


class TailorCreate(TailorBase):
    password: str = Field(..., min_length=8, max_length=128)


class TailorOut(TailorBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"