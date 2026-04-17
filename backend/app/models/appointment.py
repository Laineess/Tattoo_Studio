"""
app/models/appointment.py
Combina cotización + cita (lifecycle completo)
"""
from enum import Enum as PyEnum
from datetime import date as Date, datetime
from sqlalchemy import String, Text, Integer, Float, Date as SADate, Enum, JSON, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin
from app.models.gallery import TattooStyle, TattooSize, BodyZone


class AppointmentStatus(str, PyEnum):
    PENDING    = "pending"      # cliente envió, esperando revisión
    REVIEWED   = "reviewed"     # admin la vio
    APPROVED   = "approved"     # admin aprobó
    CONFIRMED  = "confirmed"    # cliente pagó anticipo
    REJECTED   = "rejected"
    RESCHEDULED = "rescheduled"
    COMPLETED  = "completed"    # trabajo terminado
    CANCELLED  = "cancelled"
    NO_SHOW    = "no_show"


class TimeSlot(str, PyEnum):
    MORNING   = "morning"   # turno mañana
    AFTERNOON = "afternoon" # turno tarde
    FULLDAY   = "fullday"   # ocupa todo el día


class DesignSource(str, PyEnum):
    OWN     = "own"      # diseño del cliente
    ARTIST  = "artist"   # diseño del artista


class Appointment(Base, TimestampMixin):
    __tablename__ = "appointments"

    # ── Datos del cliente ──
    client_name:    Mapped[str] = mapped_column(String(150), nullable=False)
    client_email:   Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    client_phone:   Mapped[str] = mapped_column(String(30),  nullable=False)

    # ── Datos del tatuaje ──
    style:       Mapped[TattooStyle] = mapped_column(Enum(TattooStyle), nullable=False)
    size:        Mapped[TattooSize]  = mapped_column(Enum(TattooSize),  nullable=False)
    body_zone:   Mapped[BodyZone]    = mapped_column(Enum(BodyZone),    nullable=False)
    is_color:    Mapped[bool]        = mapped_column(Boolean, default=False)
    design_source: Mapped[DesignSource] = mapped_column(Enum(DesignSource), default=DesignSource.ARTIST)
    description: Mapped[str]         = mapped_column(Text, nullable=True)   # máx 500 chars — validado en schema

    # Referencias (URLs de las imágenes subidas — máx 3)
    reference_images: Mapped[list]   = mapped_column(JSON, default=list)

    # Foto de galería de origen (si vino del botón "Quiero uno como este")
    source_gallery_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # ── Precio ──
    price_min:   Mapped[float] = mapped_column(Float, nullable=False)
    price_max:   Mapped[float] = mapped_column(Float, nullable=False)
    final_price: Mapped[float | None] = mapped_column(Float, nullable=True)  # admin puede ajustar
    multi_session: Mapped[bool] = mapped_column(Boolean, default=False)      # req 75

    # ── Puntos de energía ──
    energy_points: Mapped[int] = mapped_column(Integer, nullable=False)  # req 72-73 (no se muestra al cliente)

    # ── Cita ──
    preferred_date: Mapped[Date | None] = mapped_column(SADate, nullable=True, index=True)
    time_slot:      Mapped[TimeSlot | None] = mapped_column(Enum(TimeSlot), nullable=True)

    # ── Estado ──
    status:        Mapped[AppointmentStatus] = mapped_column(
        Enum(AppointmentStatus), default=AppointmentStatus.PENDING, nullable=False, index=True
    )
    deposit_paid:  Mapped[bool] = mapped_column(Boolean, default=False)   # req 116
    admin_notes:   Mapped[str]  = mapped_column(Text, nullable=True)
    reject_reason: Mapped[str]  = mapped_column(Text, nullable=True)      # req 112

    # Ticket para el cliente (req 89)
    ticket_number: Mapped[str]  = mapped_column(String(20), unique=True, index=True, nullable=False)

    # Recordatorios enviados (evitar duplicados)
    reminder_sent:    Mapped[bool] = mapped_column(Boolean, default=False)   # req 144
    aftercare_sent:   Mapped[bool] = mapped_column(Boolean, default=False)   # req 149
    completed_at:     Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
