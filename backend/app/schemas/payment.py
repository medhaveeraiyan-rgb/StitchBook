import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PaymentBase(BaseModel):
    amount: Decimal = Field(..., gt=0, max_digits=8, decimal_places=2)
    payment_type: str = Field(..., pattern=r"^(advance|balance|full)$")
    payment_date: date | None = None


class PaymentCreate(PaymentBase):
    pass


class PaymentOut(PaymentBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_id: uuid.UUID
    created_at: datetime


class OrderPaymentSummary(BaseModel):
    order_id: uuid.UUID
    total_amount: Decimal
    total_paid: Decimal
    balance_due: Decimal
    payments: list[PaymentOut]