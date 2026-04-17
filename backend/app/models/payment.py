"""
app/models/payment.py
Registro de pagos (anticipos) — req 146-148
"""
from enum import Enum as PyEnum
from sqlalchemy import String, Float, Integer, ForeignKey, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class PaymentStatus(str, PyEnum):
    PENDING   = "pending"
    COMPLETED = "completed"
    FAILED    = "failed"
    REFUNDED  = "refunded"


class PaymentProvider(str, PyEnum):
    STRIPE       = "stripe"
    MERCADOPAGO  = "mercadopago"
    MANUAL       = "manual"


class Payment(Base, TimestampMixin):
    __tablename__ = "payments"

    appointment_id: Mapped[int]    = mapped_column(ForeignKey("appointments.id"), index=True, nullable=False)
    amount:         Mapped[float]  = mapped_column(Float, nullable=False)
    currency:       Mapped[str]    = mapped_column(String(3), default="MXN")
    provider:       Mapped[PaymentProvider] = mapped_column(Enum(PaymentProvider), nullable=False)
    provider_ref:   Mapped[str]    = mapped_column(String(255), nullable=True, index=True)
    status:         Mapped[PaymentStatus]   = mapped_column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    raw_response:   Mapped[dict]   = mapped_column(JSON, nullable=True)
