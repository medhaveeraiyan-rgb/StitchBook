import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.models.payment import Payment
from app.schemas.payment import PaymentCreate, PaymentOut, OrderPaymentSummary
from app.crud.payment import (
    create_payment,
    get_payment_by_id,
    get_payments_for_order,
    get_total_paid_for_order,
)
from app.crud.order import get_order_by_id, update_order_status

router = APIRouter(tags=["Payments"])


def _get_owned_order_or_404(db: Session, order_id: uuid.UUID, current_tailor: Tailor):
    order = get_order_by_id(db, order_id)
    if order is None or order.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return order


def _get_owned_payment_or_404(db: Session, payment_id: uuid.UUID, current_tailor: Tailor) -> Payment:
    payment = get_payment_by_id(db, payment_id)
    if payment is None or payment.order.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found",
        )
    return payment


@router.post("/orders/{order_id}/payments", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
def add_payment(
    order_id: uuid.UUID,
    payment_in: PaymentCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    order = _get_owned_order_or_404(db, order_id, current_tailor)

    new_payment = create_payment(db, order_id, payment_in)

    total_paid = get_total_paid_for_order(db, order_id)
    if total_paid >= order.total_amount and order.status == "ready":
        update_order_status(db, order, "delivered")

    return new_payment


@router.get("/orders/{order_id}/payments", response_model=OrderPaymentSummary)
def list_payments_for_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    order = _get_owned_order_or_404(db, order_id, current_tailor)
    payments = get_payments_for_order(db, order_id)
    total_paid = get_total_paid_for_order(db, order_id)

    return OrderPaymentSummary(
        order_id=order.id,
        total_amount=order.total_amount,
        total_paid=total_paid,
        balance_due=order.total_amount - total_paid,
        payments=payments,
    )


@router.get("/payments/{payment_id}", response_model=PaymentOut)
def get_payment(
    payment_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return _get_owned_payment_or_404(db, payment_id, current_tailor)