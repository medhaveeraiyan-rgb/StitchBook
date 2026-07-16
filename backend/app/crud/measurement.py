import uuid

from sqlalchemy.orm import Session

from app.models.measurement import Measurement
from app.schemas.measurement import MeasurementCreate


def create_measurement(db: Session, family_member_id: uuid.UUID, measurement_in: MeasurementCreate) -> Measurement:
    db_measurement = Measurement(
        family_member_id=family_member_id,
        chest=measurement_in.chest,
        waist=measurement_in.waist,
        hip=measurement_in.hip,
        shoulder=measurement_in.shoulder,
        sleeve=measurement_in.sleeve,
        neck=measurement_in.neck,
        length=measurement_in.length,
        notes=measurement_in.notes,
    )
    db.add(db_measurement)
    db.commit()
    db.refresh(db_measurement)
    return db_measurement


def get_measurement_by_id(db: Session, measurement_id: uuid.UUID) -> Measurement | None:
    return db.query(Measurement).filter(Measurement.id == measurement_id).first()


def get_measurement_history_for_family_member(
    db: Session, family_member_id: uuid.UUID, skip: int = 0, limit: int = 100
) -> list[Measurement]:
    return (
        db.query(Measurement)
        .filter(Measurement.family_member_id == family_member_id)
        .order_by(Measurement.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_latest_measurement_for_family_member(db: Session, family_member_id: uuid.UUID) -> Measurement | None:
    return (
        db.query(Measurement)
        .filter(Measurement.family_member_id == family_member_id)
        .order_by(Measurement.created_at.desc())
        .first()
    )