import uuid

import sqlalchemy as sa
from sqlalchemy import CheckConstraint, Column, ForeignKey, String, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base

organization_activities = Table(
    'organization_activities',
    Base.metadata,
    Column(
        'organization_id',
        UUID(as_uuid=True),
        ForeignKey('organizations.id', ondelete='CASCADE'),
        primary_key=True
    ),
    Column(
        'activity_id',
        UUID(as_uuid=True),
        ForeignKey('activities.id', ondelete='CASCADE'),
        primary_key=True
    )
)


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    building_id = Column(
        UUID(as_uuid=True),
        ForeignKey("buildings.id", ondelete="RESTRICT"),
        nullable=False
    )

    building = relationship("Building", back_populates="organizations")
    phones = relationship(
        "OrganizationPhone",
        back_populates="organization",
        cascade="all, delete-orphan"
    )
    activities = relationship(
        "Activity",
        secondary=organization_activities,
        back_populates="organizations"
    )

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0",
            name="name_not_empty"
        ),
    )

    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}')>"
