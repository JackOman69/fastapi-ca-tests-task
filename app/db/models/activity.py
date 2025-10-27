import uuid

from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Activity(Base):
    __tablename__ = "activities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("activities.id"), nullable=True)
    level = Column(Integer, nullable=False, default=1)

    parent = relationship("Activity", remote_side=[id], back_populates="children")
    children = relationship(
        "Activity",
        back_populates="parent",
        cascade="all, delete-orphan"
    )

    organizations = relationship(
        "Organization",
        secondary="organization_activities",
        back_populates="activities"
    )

    __table_args__ = (
        CheckConstraint(
            "level >= 1 AND level <= 3",
            name="level_range"
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="name_not_empty"
        ),
    )

    def __repr__(self) -> str:
        return f"<Activity(id={self.id}, name='{self.name}', level={self.level})>"
