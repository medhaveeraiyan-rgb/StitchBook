import uuid

from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    family_member_id = Column(UUID(as_uuid=True), ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False)
    measurement_id = Column(UUID(as_uuid=True), ForeignKey("measurements.id", ondelete="RESTRICT"), nullable=False)
    dress_type = Column(String(100), nullable=False)
    order_date = Column(Date, nullable=False, server_default=func.current_date())
    delivery_date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, server_default="pending")
    total_amount = Column(Numeric(8, 2), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    family_member = relationship("FamilyMember", backref="orders")
    measurement = relationship("Measurement", backref="orders")

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'stitching', 'ready', 'delivered')", name="chk_order_status"),
        CheckConstraint("total_amount >= 0", name="chk_total_amount_nonnegative"),
        CheckConstraint("delivery_date >= order_date", name="chk_delivery_after_order"),
    )