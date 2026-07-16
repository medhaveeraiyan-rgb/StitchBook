import uuid
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class RecentOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    dress_type: str
    status: str
    order_date: date
    delivery_date: date
    total_amount: Decimal


class DashboardStats(BaseModel):
    total_customers: int
    total_family_members: int
    total_orders: int
    pending_orders: int
    stitching_orders: int
    ready_orders: int
    delivered_orders: int
    total_revenue: Decimal
    pending_amount: Decimal
    recent_orders: list[RecentOrderOut]