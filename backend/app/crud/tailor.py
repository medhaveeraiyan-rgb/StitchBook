import uuid

from sqlalchemy.orm import Session

from app.models.tailor import Tailor
from app.schemas.tailor import TailorCreate
from app.core.security import hash_password


def create_tailor(db: Session, tailor_in: TailorCreate) -> Tailor:
    hashed_password = hash_password(tailor_in.password)

    db_tailor = Tailor(
        shop_name=tailor_in.shop_name,
        email=tailor_in.email,
        password_hash=hashed_password,
        phone=tailor_in.phone,
    )

    db.add(db_tailor)
    db.commit()
    db.refresh(db_tailor)

    return db_tailor


def get_tailor_by_email(db: Session, email: str) -> Tailor | None:
    return db.query(Tailor).filter(Tailor.email == email).first()


def get_tailor_by_id(db: Session, tailor_id: uuid.UUID) -> Tailor | None:
    return db.query(Tailor).filter(Tailor.id == tailor_id).first()