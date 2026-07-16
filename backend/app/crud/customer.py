import uuid

from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


def create_customer(db: Session, tailor_id: uuid.UUID, customer_in: CustomerCreate) -> Customer:
    db_customer = Customer(
        tailor_id=tailor_id,
        phone_number=customer_in.phone_number,
    )
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def get_customer_by_id(db: Session, customer_id: uuid.UUID) -> Customer | None:
    return db.query(Customer).filter(Customer.id == customer_id).first()


def get_customer_by_phone(db: Session, tailor_id: uuid.UUID, phone_number: str) -> Customer | None:
    return (
        db.query(Customer)
        .filter(Customer.tailor_id == tailor_id, Customer.phone_number == phone_number)
        .first()
    )


def get_customers_by_tailor(db: Session, tailor_id: uuid.UUID, skip: int = 0, limit: int = 100) -> list[Customer]:
    return (
        db.query(Customer)
        .filter(Customer.tailor_id == tailor_id)
        .order_by(Customer.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_customer(db: Session, db_customer: Customer, customer_in: CustomerUpdate) -> Customer:
    update_data = customer_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)

    db.commit()
    db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, db_customer: Customer) -> None:
    db.delete(db_customer)
    db.commit()