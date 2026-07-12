import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tailor_id = Column(UUID(as_uuid=True), ForeignKey("tailors.id", ondelete="CASCADE"), nullable=False)
    phone_number = Column(String(15), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    tailor = relationship("Tailor", backref="customers")

    __table_args__ = (
        UniqueConstraint("tailor_id", "phone_number", name="uq_tailor_phone"),
        CheckConstraint("phone_number ~ '^[0-9]{10}$'", name="chk_phone_format"),
    )