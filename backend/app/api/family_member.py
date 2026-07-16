import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor

from app.models.tailor import Tailor
from app.models.customer import Customer
from app.models.family_member import FamilyMember

from app.schemas.family_member import (
    FamilyMemberCreate,
    FamilyMemberUpdate,
    FamilyMemberOut,
)

from app.crud.customer import get_customer_by_id
from app.crud.family_member import (
    create_family_member,
    get_family_member_by_id,
    get_family_members_by_customer,
    update_family_member,
    delete_family_member,
)

router = APIRouter(
    prefix="/family-members",
    tags=["Family Members"],
)


def _get_owned_customer_or_404(
    db: Session,
    customer_id: uuid.UUID,
    current_tailor: Tailor,
) -> Customer:
    customer = get_customer_by_id(db, customer_id)

    if customer is None or customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    return customer


def _get_owned_family_member_or_404(
    db: Session,
    family_member_id: uuid.UUID,
    current_tailor: Tailor,
) -> FamilyMember:
    family_member = get_family_member_by_id(db, family_member_id)

    if (
        family_member is None
        or family_member.customer.tailor_id != current_tailor.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Family member not found",
        )

    return family_member


@router.post(
    "/",
    response_model=FamilyMemberOut,
    status_code=status.HTTP_201_CREATED,
)
def create_new_family_member(
    family_member_in: FamilyMemberCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_customer_or_404(
        db,
        family_member_in.customer_id,
        current_tailor,
    )

    return create_family_member(db, family_member_in)


@router.get(
    "/customer/{customer_id}",
    response_model=list[FamilyMemberOut],
)
def list_family_members(
    customer_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_customer_or_404(
        db,
        customer_id,
        current_tailor,
    )

    return get_family_members_by_customer(
        db,
        customer_id,
    )


@router.get(
    "/{family_member_id}",
    response_model=FamilyMemberOut,
)
def get_family_member(
    family_member_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return _get_owned_family_member_or_404(
        db,
        family_member_id,
        current_tailor,
    )


@router.put(
    "/{family_member_id}",
    response_model=FamilyMemberOut,
)
def update_existing_family_member(
    family_member_id: uuid.UUID,
    family_member_in: FamilyMemberUpdate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_family_member = _get_owned_family_member_or_404(
        db,
        family_member_id,
        current_tailor,
    )

    return update_family_member(
        db,
        db_family_member,
        family_member_in,
    )


@router.delete(
    "/{family_member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_existing_family_member(
    family_member_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_family_member = _get_owned_family_member_or_404(
        db,
        family_member_id,
        current_tailor,
    )

    delete_family_member(
        db,
        db_family_member,
    )