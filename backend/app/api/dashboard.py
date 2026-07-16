from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.schemas.dashboard import DashboardStats
from app.crud.dashboard import (
    get_total_customers,
    get_total_family_members,
    get_total_orders,
    get_order_count_by_status,
    get_total_revenue,
    get_pending_amount,
    get_recent_orders,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    tailor_id = current_tailor.id

    return DashboardStats(
        total_customers=get_total_customers(db, tailor_id),
        total_family_members=get_total_family_members(db, tailor_id),
        total_orders=get_total_orders(db, tailor_id),
        pending_orders=get_order_count_by_status(db, tailor_id, "pending"),
        stitching_orders=get_order_count_by_status(db, tailor_id, "stitching"),
        ready_orders=get_order_count_by_status(db, tailor_id, "ready"),
        delivered_orders=get_order_count_by_status(db, tailor_id, "delivered"),
        total_revenue=get_total_revenue(db, tailor_id),
        pending_amount=get_pending_amount(db, tailor_id),
        recent_orders=get_recent_orders(db, tailor_id, limit=5),
    )