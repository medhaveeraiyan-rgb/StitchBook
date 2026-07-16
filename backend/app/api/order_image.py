import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.models.order_image import OrderImage
from app.schemas.order_image import OrderImageCreate, OrderImageOut
from app.crud.order_image import (
    create_order_image,
    get_order_image_by_id,
    get_images_for_order,
    delete_order_image,
)
from app.crud.order import get_order_by_id

router = APIRouter(tags=["Order Images"])


def _get_owned_order_or_404(db: Session, order_id: uuid.UUID, current_tailor: Tailor):
    order = get_order_by_id(db, order_id)
    if order is None or order.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return order


def _get_owned_image_or_404(db: Session, image_id: uuid.UUID, current_tailor: Tailor) -> OrderImage:
    image = get_order_image_by_id(db, image_id)
    if image is None or image.order.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found",
        )
    return image


@router.post(
    "/orders/{order_id}/images",
    response_model=OrderImageOut,
    status_code=status.HTTP_201_CREATED,
)
def add_order_image(
    order_id: uuid.UUID,
    image_in: OrderImageCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_order_or_404(db, order_id, current_tailor)
    return create_order_image(db, order_id, image_in)


@router.get("/orders/{order_id}/images", response_model=list[OrderImageOut])
def list_order_images(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_order_or_404(db, order_id, current_tailor)
    return get_images_for_order(db, order_id)


@router.delete("/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_image(
    image_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    db_image = _get_owned_image_or_404(db, image_id, current_tailor)
    delete_order_image(db, db_image)