"""
app/schemas/appointment.py
Pydantic schemas para cotizaciones/citas
"""
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator
import re

from app.models.gallery import TattooStyle, TattooSize, BodyZone
from app.models.appointment import AppointmentStatus, TimeSlot, DesignSource


# ── Validators compartidos ─────────────────────
def validate_phone(v: str) -> str:
    """req 51: solo números (permite + y espacios que se limpian)"""
    cleaned = re.sub(r"[\s\-\(\)]", "", v)
    if not re.match(r"^\+?\d{10,15}$", cleaned):
        raise ValueError("El teléfono debe contener solo números (10-15 dígitos)")
    return cleaned


# ── Creación de cotización ────────────────────
class AppointmentCreate(BaseModel):
    # Datos personales (req 47-49)
    client_name:  str       = Field(..., min_length=2, max_length=150)
    client_email: EmailStr                                              # req 50
    client_phone: str       = Field(..., min_length=10, max_length=30)  # req 51

    # Tatuaje (req 52-54, 62)
    style:     TattooStyle
    size:      TattooSize
    body_zone: BodyZone
    is_color:  bool = False
    design_source: DesignSource = DesignSource.ARTIST

    # Descripción opcional — máx 500 chars (req 55, 56, 63)
    description: Optional[str] = Field(default=None, max_length=500)

    # Referencias opcionales — hasta 3 URLs (req 57, 63)
    reference_images: List[str] = Field(default_factory=list, max_length=3)

    # Origen desde "Quiero uno como este" (req 40)
    source_gallery_id: Optional[int] = None

    # Fecha preferida (opcional si el cotizador es previo al calendario)
    preferred_date: Optional[date] = None
    time_slot:      Optional[TimeSlot] = None

    @field_validator("client_phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return validate_phone(v)


# ── Output ────────────────────────────────────
class AppointmentRead(BaseModel):
    id: int
    ticket_number: str
    client_name:   str
    client_email:  str
    client_phone:  str
    style:    TattooStyle
    size:     TattooSize
    body_zone: BodyZone
    is_color: bool
    design_source: DesignSource
    description: Optional[str]
    reference_images: List[str]
    price_min:   float
    price_max:   float
    final_price: Optional[float]
    energy_points: int
    multi_session: bool
    preferred_date: Optional[date]
    time_slot: Optional[TimeSlot]
    status:  AppointmentStatus
    deposit_paid: bool
    admin_notes:   Optional[str]
    reject_reason: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Vista pública reducida (para el cliente tras enviar)
class AppointmentPublicRead(BaseModel):
    ticket_number: str
    status:     AppointmentStatus
    price_min:  float
    price_max:  float
    preferred_date: Optional[date]
    time_slot: Optional[TimeSlot]

    class Config:
        from_attributes = True


# ── Actualizaciones del admin ─────────────────
class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus
    reject_reason: Optional[str] = None
    admin_notes:   Optional[str] = None
    final_price:   Optional[float] = None   # req 111 — admin ajusta
    deposit_paid:  Optional[bool] = None    # req 116


class AppointmentReschedule(BaseModel):
    """req 113-114 — sugerir otro día"""
    new_date:  date
    new_slot:  Optional[TimeSlot] = None
    message:   Optional[str] = None


class AppointmentManualCreate(AppointmentCreate):
    """req 122-123 — admin agrega cita manual"""
    status: AppointmentStatus = AppointmentStatus.APPROVED


# ── Cotización preview (cálculo sin guardar) ─
class QuotePreview(BaseModel):
    style:    TattooStyle
    size:     TattooSize
    body_zone: BodyZone
    is_color: bool = False
    design_source: DesignSource = DesignSource.ARTIST


class QuotePreviewResponse(BaseModel):
    price_min:    float
    price_max:    float
    energy_points: int
    multi_session: bool
    formatted:     str    # "$1,500 - $2,000 MXN"
    disclaimer:    str
