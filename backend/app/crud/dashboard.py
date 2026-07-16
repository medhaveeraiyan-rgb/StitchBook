import uuid
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.family_member import FamilyMember
from app.models.order import Order
from app.models.payment import Payment


def get_total_customers(db: Session, tailor_id: uuid.UUID) -> int:
    return (
        db.query(func.count(Customer.id))
        .filter(Customer.tailor_id == tailor_id)
        .scalar()
    ) or 0


def get_total_family_members(db: Session, tailor_id: uuid.UUID) -> int:
    return (
        db.query(func.count(FamilyMember.id))
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id)
        .scalar()
    ) or 0


def _order_query(db: Session, tailor_id: uuid.UUID):
    return (
        db.query(Order)
        .join(FamilyMember, Order.family_member_id == FamilyMember.id)
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id)
    )


def get_total_orders(db: Session, tailor_id: uuid.UUID) -> int:
    return (
        db.query(func.count(Order.id))
        .join(FamilyMember, Order.family_member_id == FamilyMember.id)
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id)
        .scalar()
    ) or 0


def get_order_count_by_status(db: Session, tailor_id: uuid.UUID, status_value: str) -> int:
    return (
        db.query(func.count(Order.id))
        .join(FamilyMember, Order.family_member_id == FamilyMember.id)
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id, Order.status == status_value)
        .scalar()
    ) or 0


def get_total_revenue(db: Session, tailor_id: uuid.UUID) -> Decimal:
    result = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .join(Order, Payment.order_id == Order.id)
        .join(FamilyMember, Order.family_member_id == FamilyMember.id)
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id)
        .scalar()
    )
    return Decimal(result)


def get_pending_amount(db: Session, tailor_id: uuid.UUID) -> Decimal:
    total_order_value = (
        db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .join(FamilyMember, Order.family_member_id == FamilyMember.id)
        .join(Customer, FamilyMember.customer_id == Customer.id)
        .filter(Customer.tailor_id == tailor_id)
        .scalar()
    )
    total_paid = get_total_revenue(db, tailor_id)
    return Decimal(total_order_value) - total_paid


def get_recent_orders(db: Session, tailor_id: uuid.UUID, limit: int = 5) -> list[Order]:
    return (
        _order_query(db, tailor_id)
        .order_by(Order.created_at.desc())
        .limit(limit)
        .all()
    )