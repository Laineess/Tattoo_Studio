"""
app/models/settings.py
Configuración de negocio editable desde el panel admin (req 74, 134, 135, 138-140)
"""
from sqlalchemy import String, Text, JSON, Integer, Boolean, Float, Date
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date as DateType

from app.db.base import Base, TimestampMixin


class StudioSettings(Base, TimestampMixin):
    """Una sola fila — singleton"""
    __tablename__ = "studio_settings"

    # Bio y redes (req 134, 135)
    bio:              Mapped[str] = mapped_column(Text, nullable=True)
    tagline:          Mapped[str] = mapped_column(String(255), nullable=True)
    instagram_url:    Mapped[str] = mapped_column(String(500), nullable=True)
    facebook_url:     Mapped[str] = mapped_column(String(500), nullable=True)
    tiktok_url:       Mapped[str] = mapped_column(String(500), nullable=True)
    whatsapp_number:  Mapped[str] = mapped_column(String(30), nullable=True)

    # Sistema de precios (req 74, 139)
    # JSON: { "pequeño": 800, "mediano": 1800, ... }
    size_prices:         Mapped[dict] = mapped_column(JSON, default=dict)
    style_multipliers:   Mapped[dict] = mapped_column(JSON, default=dict)
    zone_multipliers:    Mapped[dict] = mapped_column(JSON, default=dict)
    color_surcharge:     Mapped[float] = mapped_column(Float, default=200.0)
    own_design_surcharge: Mapped[float] = mapped_column(Float, default=0.0)

    # Sistema de puntos (req 138)
    daily_energy_points: Mapped[int] = mapped_column(Integer, default=100)
    size_energy_cost:    Mapped[dict] = mapped_column(JSON, default=dict)  # {"pequeño": 20, ...}

    # Booking (req 84, 93)
    min_booking_lead_days: Mapped[int] = mapped_column(Integer, default=2)
    rest_weekdays:         Mapped[list] = mapped_column(JSON, default=list)  # [6] = domingo

    # Anticipos (req 140)
    require_deposit:   Mapped[bool] = mapped_column(Boolean, default=False)
    deposit_percent:   Mapped[float] = mapped_column(Float, default=30.0)


class BlockedDay(Base, TimestampMixin):
    """Días bloqueados manualmente por el admin (req 121)"""
    __tablename__ = "blocked_days"

    blocked_date: Mapped[DateType] = mapped_column(Date, unique=True, index=True, nullable=False)
    reason:       Mapped[str] = mapped_column(String(255), nullable=True)
