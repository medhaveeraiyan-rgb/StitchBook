import uuid

from sqlalchemy.orm import Session

from app.models.family_member import FamilyMember
from app.schemas.family_member import FamilyMemberCreate, FamilyMemberUpdate


def create_family_member(
    db: Session,
    family_member_in: FamilyMemberCreate,
) -> FamilyMember:
    db_family_member = FamilyMember(
        customer_id=family_member_in.customer_id,
        full_name=family_member_in.full_name,
        gender=family_member_in.gender,
        relation=family_member_in.relation,
        notes=family_member_in.notes,
    )

    db.add(db_family_member)
    db.commit()
    db.refresh(db_family_member)
    return db_family_member


def get_family_member_by_id(
    db: Session,
    family_member_id: uuid.UUID,
) -> FamilyMember | None:
    return (
        db.query(FamilyMember)
        .filter(FamilyMember.id == family_member_id)
        .first()
    )


def get_family_members_by_customer(
    db: Session,
    customer_id: uuid.UUID,
) -> list[FamilyMember]:
    return (
        db.query(FamilyMember)
        .filter(FamilyMember.customer_id == customer_id)
        .order_by(FamilyMember.created_at.desc())
        .all()
    )


def update_family_member(
    db: Session,
    db_family_member: FamilyMember,
    family_member_in: FamilyMemberUpdate,
) -> FamilyMember:
    update_data = family_member_in.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_family_member, field, value)

    db.commit()
    db.refresh(db_family_member)
    return db_family_member


def delete_family_member(
    db: Session,
    db_family_member: FamilyMember,
) -> None:
    db.delete(db_family_member)
    db.commit()