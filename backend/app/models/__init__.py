"""
app/models/__init__.py
Imports agregados para Alembic y para crear todas las tablas
"""
from app.db.base import Base
from app.models.user import User, UserRole
from app.models.artist import Artist
from app.models.gallery import GalleryItem, TattooStyle, TattooSize, BodyZone
from app.models.appointment import Appointment, AppointmentStatus, TimeSlot, DesignSource
from app.models.settings import StudioSettings, BlockedDay
from app.models.payment import Payment, PaymentStatus, PaymentProvider

__all__ = [
    "Base",
    "User", "UserRole",
    "Artist",
    "GalleryItem", "TattooStyle", "TattooSize", "BodyZone",
    "Appointment", "AppointmentStatus", "TimeSlot", "DesignSource",
    "StudioSettings", "BlockedDay",
    "Payment", "PaymentStatus", "PaymentProvider",
]
