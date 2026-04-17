"""
app/services/scheduler.py
Tareas programadas — req 144 (recordatorio 24h), 149 (cuidados post-tatuaje)
"""
import asyncio
from datetime import date, timedelta, datetime
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.appointment import Appointment, AppointmentStatus
from app.services.mailer import send_email
from app.core.config import settings


async def send_24h_reminders():
    """req 144-145 — 1 día antes de la cita."""
    db: Session = SessionLocal()
    try:
        tomorrow = date.today() + timedelta(days=1)
        appts = db.query(Appointment).filter(
            Appointment.preferred_date == tomorrow,
            Appointment.status.in_([AppointmentStatus.APPROVED, AppointmentStatus.CONFIRMED]),
            Appointment.reminder_sent.is_(False),
        ).all()
        for a in appts:
            send_email(a.client_email, "reminder_24h", {
                "name": a.client_name,
                "date": str(a.preferred_date),
                "slot": a.time_slot.value if a.time_slot else "día completo",
            })
            a.reminder_sent = True
        db.commit()
    finally:
        db.close()


async def send_aftercare_emails():
    """req 149-150 — 1 día después de la cita terminada."""
    db: Session = SessionLocal()
    try:
        yesterday = date.today() - timedelta(days=1)
        appts = db.query(Appointment).filter(
            Appointment.preferred_date == yesterday,
            Appointment.status == AppointmentStatus.COMPLETED,
            Appointment.aftercare_sent.is_(False),
        ).all()
        review_link = settings.studio_instagram or "https://g.page/r/your-review-link"
        for a in appts:
            send_email(a.client_email, "aftercare", {
                "name": a.client_name,
                "review_link": review_link,
            })
            a.aftercare_sent = True
        db.commit()
    finally:
        db.close()


async def scheduler_loop():
    """Corre ambas tareas cada hora. En producción usar APScheduler o Celery."""
    while True:
        try:
            await send_24h_reminders()
            await send_aftercare_emails()
        except Exception as e:
            print(f"[SCHEDULER-ERROR] {e}")
        await asyncio.sleep(60 * 60)   # 1h
