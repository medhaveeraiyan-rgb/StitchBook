import uuid

from sqlalchemy.orm import Session

from app.models.order_image import OrderImage
from app.schemas.order_image import OrderImageCreate


def create_order_image(db: Session, order_id: uuid.UUID, image_in: OrderImageCreate) -> OrderImage:
    db_image = OrderImage(
        order_id=order_id,
        image_url=image_in.image_url,
        public_id=image_in.public_id,
    )
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image


def get_order_image_by_id(db: Session, image_id: uuid.UUID) -> OrderImage | None:
    return db.query(OrderImage).filter(OrderImage.id == image_id).first()


def get_images_for_order(db: Session, order_id: uuid.UUID) -> list[OrderImage]:
    return (
        db.query(OrderImage)
        .filter(OrderImage.order_id == order_id)
        .order_by(OrderImage.uploaded_at.desc())
        .all()
    )


def delete_order_image(db: Session, db_image: OrderImage) -> None:
    db.delete(db_image)
    db.commit()