import uuid

from sqlalchemy import Column, Numeric, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    family_member_id = Column(UUID(as_uuid=True), ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False)
    chest = Column(Numeric(5, 2), nullable=True)
    waist = Column(Numeric(5, 2), nullable=True)
    hip = Column(Numeric(5, 2), nullable=True)
    shoulder = Column(Numeric(5, 2), nullable=True)
    sleeve = Column(Numeric(5, 2), nullable=True)
    neck = Column(Numeric(5, 2), nullable=True)
    length = Column(Numeric(5, 2), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    family_member = relationship("FamilyMember", backref="measurements")

    __table_args__ = (
        CheckConstraint("chest IS NULL OR chest > 0", name="chk_chest_positive"),
        CheckConstraint("waist IS NULL OR waist > 0", name="chk_waist_positive"),
        CheckConstraint("hip IS NULL OR hip > 0", name="chk_hip_positive"),
        CheckConstraint("shoulder IS NULL OR shoulder > 0", name="chk_shoulder_positive"),
        CheckConstraint("sleeve IS NULL OR sleeve > 0", name="chk_sleeve_positive"),
        CheckConstraint("neck IS NULL OR neck > 0", name="chk_neck_positive"),
        CheckConstraint("length IS NULL OR length > 0", name="chk_length_positive"),
    )