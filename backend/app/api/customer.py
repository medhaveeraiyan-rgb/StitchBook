import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerOut
from app.crud.customer import (
    create_customer,
    get_customer_by_id,
    get_customer_by_phone,
    get_customers_by_tailor,
    update_customer,
    delete_customer,
)

router = APIRouter(prefix="/customers", tags=["Customers"])


def _get_owned_customer_or_404(db: Session, customer_id: uuid.UUID, current_tailor: Tailor) -> Customer:
    customer = get_customer_by_id(db, customer_id)
    if customer is None or customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )
    return customer


@router.post("/", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_new_customer(
    customer_in: CustomerCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    existing = get_customer_by_phone(db, current_tailor.id, customer_in.phone_number)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A customer with this phone number already exists",
        )
    return create_customer(db, current_tailor.id, customer_in)


@router.get("/", response_model=list[CustomerOut])
def list_customers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return get_customers_by_tailor(db, current_tailor.id, skip=skip, limit=limit)


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(
    customer_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return _get_owned_customer_or_404(db, customer_id, current_tailor)


@router.put("/{customer_id}", response_model=CustomerOut)
def update_existing_customer(
    customer_id: uuid.UUID,
    customer_in: CustomerUpdate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_customer = _get_owned_customer_or_404(db, customer_id, current_tailor)
    return update_customer(db, db_customer, customer_in)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_customer(
    customer_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_customer = _get_owned_customer_or_404(db, customer_id, current_tailor)
    delete_customer(db, db_customer)