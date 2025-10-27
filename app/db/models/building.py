import os
import uuid

from sqlalchemy import CheckConstraint, Column, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base

USE_POSTGIS = not os.getenv("TESTING", "false").lower() == "true"

if USE_POSTGIS:
    try:
        from geoalchemy2 import Geography
        from geoalchemy2.functions import ST_MakePoint, ST_SetSRID
    except ImportError:
        USE_POSTGIS = False


class Building(Base):
    __tablename__ = "buildings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    address = Column(String(500), nullable=False)
    latitude = Column(Numeric(10, 8), nullable=False)
    longitude = Column(Numeric(11, 8), nullable=False)

    if USE_POSTGIS:
        location = Column(Geography(geometry_type='POINT', srid=4326))

    organizations = relationship("Organization", back_populates="building")

    __table_args__ = (
        CheckConstraint(
            "latitude >= -90 AND latitude <= 90",
            name="latitude_range"
        ),
        CheckConstraint(
            "longitude >= -180 AND longitude <= 180",
            name="longitude_range"
        ),
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        if USE_POSTGIS and hasattr(self, 'latitude') and hasattr(self, 'longitude'):
            self.location = ST_SetSRID(
                ST_MakePoint(float(self.longitude), float(self.latitude)),
                4326
            )

    def __repr__(self) -> str:
        return f"<Building(id={self.id}, address='{self.address}')>"
