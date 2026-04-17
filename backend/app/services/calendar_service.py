"""
app/services/calendar_service.py
Lógica del calendario inteligente — req 76-95, 119-123
"""
from datetime import date, timedelta, datetime
from calendar import monthrange
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract

from app.models.appointment import Appointment, AppointmentStatus, TimeSlot
from app.models.settings import BlockedDay
from app.services.pricing import get_active_settings


# Estados que "gastan" puntos (apartados del calendario)
BLOCKING_STATUSES = (
    AppointmentStatus.APPROVED,
    AppointmentStatus.CONFIRMED,
    AppointmentStatus.RESCHEDULED,
)


def _points_used_on(db: Session, d: date) -> int:
    """Suma de puntos de las citas aprobadas/confirmadas para ese día."""
    total = db.query(func.coalesce(func.sum(Appointment.energy_points), 0)).filter(
        Appointment.preferred_date == d,
        Appointment.status.in_(BLOCKING_STATUSES),
    ).scalar()
    return int(total or 0)


def _is_blocked_manually(db: Session, d: date) -> bool:
    """req 121 — admin bloqueó el día."""
    return db.query(BlockedDay).filter(BlockedDay.blocked_date == d).first() is not None


def _slots_used(db: Session, d: date) -> Dict[str, int]:
    """Retorna puntos usados por turno (mañana/tarde)."""
    rows = db.query(Appointment.time_slot, func.sum(Appointment.energy_points)).filter(
        Appointment.preferred_date == d,
        Appointment.status.in_(BLOCKING_STATUSES),
    ).group_by(Appointment.time_slot).all()
    out = {"morning": 0, "afternoon": 0, "fullday": 0}
    for slot, pts in rows:
        key = slot.value if slot else "fullday"
        out[key] = int(pts or 0)
    return out


def build_client_calendar(
    db: Session,
    month: int,
    year: int,
    tattoo_points: int,
) -> List[dict]:
    """
    Construye el calendario para el cliente para (month, year), dado que el tatuaje pedido
    gasta `tattoo_points`. req 79-82.
    """
    cfg = get_active_settings(db)
    daily_total = cfg.daily_energy_points or 100
    lead_days   = cfg.min_booking_lead_days or 2
    rest_days   = set(cfg.rest_weekdays or [])

    today        = date.today()
    min_allowed  = today + timedelta(days=lead_days)   # req 84
    _, days_in_month = monthrange(year, month)

    days: List[dict] = []
    for day in range(1, days_in_month + 1):
        d = date(year, month, day)

        # req 77 — días pasados
        if d < today:
            days.append({
                "date": d, "status": "past", "color": "gray",
                "selectable": False, "slots_available": [],
            })
            continue

        # req 84 — lead time mínimo
        if d < min_allowed:
            days.append({
                "date": d, "status": "blocked", "color": "gray",
                "selectable": False, "slots_available": [],
            })
            continue

        # req 93 — días de descanso
        if d.weekday() in rest_days:
            days.append({
                "date": d, "status": "rest", "color": "gray",
                "selectable": False, "slots_available": [],
            })
            continue

        # req 121 — bloqueado por admin
        if _is_blocked_manually(db, d):
            days.append({
                "date": d, "status": "blocked", "color": "gray",
                "selectable": False, "slots_available": [],
            })
            continue

        # ── cálculo de puntos disponibles ──
        used   = _points_used_on(db, d)
        free   = daily_total - used

        # req 79-81: colores
        if free < tattoo_points:
            color, status, selectable = "red", "full", False       # req 81
        elif free - tattoo_points < daily_total * 0.15:
            color, status, selectable = "yellow", "tight", True    # req 80
        else:
            color, status, selectable = "green", "available", True # req 79

        # slots (req 86-87)
        if tattoo_points >= daily_total:
            slots = []                  # ocupa todo el día → no hay turnos
        else:
            slot_cap = daily_total / 2
            slots_used = _slots_used(db, d)
            possible = []
            if slots_used["morning"]   + tattoo_points <= slot_cap: possible.append("morning")
            if slots_used["afternoon"] + tattoo_points <= slot_cap: possible.append("afternoon")
            slots = possible or ["morning", "afternoon"]   # fallback permisivo

        days.append({
            "date": d, "status": status, "color": color,
            "selectable": selectable, "slots_available": slots,
        })

    return days


def build_admin_calendar(
    db: Session, month: int, year: int
) -> List[dict]:
    """Vista interna — req 119-120."""
    cfg = get_active_settings(db)
    daily_total = cfg.daily_energy_points or 100
    rest_days   = set(cfg.rest_weekdays or [])

    _, days_in_month = monthrange(year, month)
    result = []

    for day in range(1, days_in_month + 1):
        d = date(year, month, day)
        used = _points_used_on(db, d)
        appts = db.query(Appointment.id).filter(
            Appointment.preferred_date == d,
            Appointment.status.in_(BLOCKING_STATUSES),
        ).all()

        result.append({
            "date": d,
            "points_used":   used,
            "points_total":  daily_total,
            "points_free":   daily_total - used,
            "appointments":  [a[0] for a in appts],
            "is_blocked":    _is_blocked_manually(db, d),
            "is_rest_day":   d.weekday() in rest_days,
        })

    return result


def can_book(db: Session, d: date, tattoo_points: int) -> Tuple[bool, str]:
    """Valida al momento de enviar — req 62, 110."""
    cfg = get_active_settings(db)
    today = date.today()

    if d < today:                       return False, "La fecha ya pasó."
    if d < today + timedelta(days=cfg.min_booking_lead_days or 2):
        return False, f"Se requiere al menos {cfg.min_booking_lead_days} días de anticipación."
    if d.weekday() in (cfg.rest_weekdays or []):
        return False, "Día de descanso del artista."
    if _is_blocked_manually(db, d):     return False, "Día bloqueado por el estudio."

    used = _points_used_on(db, d)
    if used + tattoo_points > (cfg.daily_energy_points or 100):
        return False, "El artista no tiene energía suficiente este día. Elige otra fecha."

    return True, ""
