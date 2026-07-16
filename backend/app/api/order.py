import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate
from app.crud.order import (
    create_order,
    get_order_by_id,
    get_orders_for_family_member,
    update_order_status,
)
from app.crud.family_member import get_family_member_by_id

router = APIRouter(tags=["Orders"])


def _get_owned_family_member_or_404(db: Session, family_member_id: uuid.UUID, current_tailor: Tailor):
    family_member = get_family_member_by_id(db, family_member_id)
    if family_member is None or family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Family member not found",
        )
    return family_member


def _get_owned_order_or_404(db: Session, order_id: uuid.UUID, current_tailor: Tailor) -> Order:
    order = get_order_by_id(db, order_id)
    if order is None or order.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return order


@router.post("/orders/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_new_order(
    order_in: OrderCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_family_member_or_404(db, order_in.family_member_id, current_tailor)

    new_order = create_order(db, order_in.family_member_id, order_in)
    if new_order is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This family member has no measurements on file. Record measurements before creating an order.",
        )
    return new_order


@router.get("/orders/{order_id}", response_model=OrderOut)
def get_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return _get_owned_order_or_404(db, order_id, current_tailor)


@router.get("/family-members/{family_member_id}/orders", response_model=list[OrderOut])
def list_orders_for_family_member(
    family_member_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_family_member_or_404(db, family_member_id, current_tailor)
    return get_orders_for_family_member(db, family_member_id, skip=skip, limit=limit)


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
def update_status(
    order_id: uuid.UUID,
    status_in: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_order = _get_owned_order_or_404(db, order_id, current_tailor)
    return update_order_status(db, db_order, status_in.status)