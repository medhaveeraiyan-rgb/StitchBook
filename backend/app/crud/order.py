import uuid

from sqlalchemy.orm import Session

from app.models.order import Order
from app.schemas.order import OrderCreate
from app.crud.measurement import get_latest_measurement_for_family_member


def create_order(db: Session, family_member_id: uuid.UUID, order_in: OrderCreate) -> Order | None:
    latest_measurement = get_latest_measurement_for_family_member(db, family_member_id)
    if latest_measurement is None:
        return None

    db_order = Order(
        family_member_id=family_member_id,
        measurement_id=latest_measurement.id,
        dress_type=order_in.dress_type,
        order_date=order_in.order_date,
        delivery_date=order_in.delivery_date,
        total_amount=order_in.total_amount,
        notes=order_in.notes,
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


def get_order_by_id(db: Session, order_id: uuid.UUID) -> Order | None:
    return db.query(Order).filter(Order.id == order_id).first()


def get_orders_for_family_member(
    db: Session, family_member_id: uuid.UUID, skip: int = 0, limit: int = 100
) -> list[Order]:
    return (
        db.query(Order)
        .filter(Order.family_member_id == family_member_id)
        .order_by(Order.order_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_order_status(db: Session, db_order: Order, new_status: str) -> Order:
    db_order.status = new_status
    db.commit()
    db.refresh(db_order)
    return db_order