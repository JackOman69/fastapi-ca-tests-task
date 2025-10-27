import uuid

from sqlalchemy import CheckConstraint, Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class OrganizationPhone(Base):
    __tablename__ = "organization_phones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False
    )
    phone_number = Column(String(20), nullable=False)
    organization = relationship("Organization", back_populates="phones")

    __table_args__ = (
        CheckConstraint("length(trim(phone_number)) > 0", name="org_phones_format"),
    )

    def __repr__(self) -> str:
        return f"<OrganizationPhone(id={self.id}, phone='{self.phone_number}')>"
