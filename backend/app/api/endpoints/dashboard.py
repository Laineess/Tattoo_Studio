"""
app/api/endpoints/dashboard.py
Panel inicial del admin — req 99-101
"""
from datetime import date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.deps import get_db, require_staff
from app.models.user import User
from app.models.appointment import Appointment, AppointmentStatus


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
    _: User = Depends(require_staff),
):
    today = date.today()
    month_start = today.replace(day=1)

    pending_count = db.query(func.count(Appointment.id)).filter(
        Appointment.status == AppointmentStatus.PENDING,
    ).scalar() or 0

    today_list = db.query(Appointment).filter(
        Appointment.preferred_date == today,
        Appointment.status.in_([AppointmentStatus.APPROVED, AppointmentStatus.CONFIRMED]),
    ).all()

    # req 101 — proyección mes
    month_revenue = db.query(func.coalesce(func.sum(
        func.coalesce(Appointment.final_price, (Appointment.price_min + Appointment.price_max) / 2)
    ), 0)).filter(
        Appointment.preferred_date >= month_start,
        Appointment.preferred_date <= today.replace(day=28) + timedelta(days=4),
        Appointment.status.in_([AppointmentStatus.APPROVED, AppointmentStatus.CONFIRMED, AppointmentStatus.COMPLETED]),
    ).scalar() or 0

    return {
        "pending_count":  int(pending_count),
        "today_appointments": [
            {
                "id":     a.id,
                "ticket": a.ticket_number,
                "name":   a.client_name,
                "style":  a.style.value,
                "zone":   a.body_zone.value,
                "slot":   a.time_slot.value if a.time_slot else None,
            } for a in today_list
        ],
        "month_revenue_projected": float(month_revenue),
    }
