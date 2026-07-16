import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_tailor
from app.models.tailor import Tailor
from app.models.measurement import Measurement
from app.schemas.measurement import MeasurementCreate, MeasurementOut
from app.crud.measurement import (
    create_measurement,
    get_measurement_by_id,
    get_measurement_history_for_family_member,
    get_latest_measurement_for_family_member,
)
from app.crud.family_member import get_family_member_by_id

router = APIRouter(tags=["Measurements"])


def _get_owned_family_member_or_404(db: Session, family_member_id: uuid.UUID, current_tailor: Tailor):
    family_member = get_family_member_by_id(db, family_member_id)
    if family_member is None or family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Family member not found",
        )
    return family_member


def _get_owned_measurement_or_404(db: Session, measurement_id: uuid.UUID, current_tailor: Tailor) -> Measurement:
    measurement = get_measurement_by_id(db, measurement_id)
    if measurement is None or measurement.family_member.customer.tailor_id != current_tailor.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Measurement not found",
        )
    return measurement


@router.post(
    "/family-members/{family_member_id}/measurements",
    response_model=MeasurementOut,
    status_code=status.HTTP_201_CREATED,
)
def add_measurement(
    family_member_id: uuid.UUID,
    measurement_in: MeasurementCreate,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_family_member_or_404(db, family_member_id, current_tailor)
    return create_measurement(db, family_member_id, measurement_in)


@router.get(
    "/family-members/{family_member_id}/measurements",
    response_model=list[MeasurementOut],
)
def list_measurement_history(
    family_member_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_family_member_or_404(db, family_member_id, current_tailor)
    return get_measurement_history_for_family_member(db, family_member_id, skip=skip, limit=limit)


@router.get(
    "/family-members/{family_member_id}/measurements/latest",
    response_model=MeasurementOut,
)
def get_latest_measurement(
    family_member_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    _get_owned_family_member_or_404(db, family_member_id, current_tailor)
    latest = get_latest_measurement_for_family_member(db, family_member_id)
    if latest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No measurements recorded for this family member yet",
        )
    return latest


@router.get("/measurements/{measurement_id}", response_model=MeasurementOut)
def get_measurement(
    measurement_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_tailor: Tailor = Depends(get_current_tailor),
):
    return _get_owned_measurement_or_404(db, measurement_id, current_tailor)