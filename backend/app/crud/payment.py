import uuid
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.schemas.payment import PaymentCreate


def create_payment(db: Session, order_id: uuid.UUID, payment_in: PaymentCreate) -> Payment:
    db_payment = Payment(
        order_id=order_id,
        amount=payment_in.amount,
        payment_type=payment_in.payment_type,
        payment_date=payment_in.payment_date,
    )
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment


def get_payment_by_id(db: Session, payment_id: uuid.UUID) -> Payment | None:
    return db.query(Payment).filter(Payment.id == payment_id).first()


def get_payments_for_order(db: Session, order_id: uuid.UUID) -> list[Payment]:
    return (
        db.query(Payment)
        .filter(Payment.order_id == order_id)
        .order_by(Payment.created_at.desc())
        .all()
    )


def get_total_paid_for_order(db: Session, order_id: uuid.UUID) -> Decimal:
    payments = get_payments_for_order(db, order_id)
    return sum((p.amount for p in payments), Decimal("0.00"))