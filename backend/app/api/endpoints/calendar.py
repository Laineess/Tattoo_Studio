"""
app/api/endpoints/calendar.py
Calendario inteligente — req 76-95, 119-123
"""
from datetime import date
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.models.user import User
from app.models.settings import BlockedDay
from app.schemas.calendar import CalendarResponse, DayAvailability, AdminCalendarResponse, AdminDayInfo
from app.schemas.settings import BlockedDayCreate, BlockedDayRead
from app.services.calendar_service import build_client_calendar, build_admin_calendar
from app.services.pricing import get_active_settings


router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("", response_model=CalendarResponse)
def client_calendar(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(..., ge=2024, le=2100),
    tattoo_points: int = Query(..., ge=1, le=200),
    db: Session = Depends(get_db),
):
    cfg = get_active_settings(db)
    days = build_client_calendar(db, month, year, tattoo_points)
    return CalendarResponse(
        month=month, year=year,
        days=[DayAvailability(**d) for d in days],
        rest_days=cfg.rest_weekdays or [],
    )


@router.get("/admin", response_model=AdminCalendarResponse)
def admin_calendar(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(..., ge=2024, le=2100),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return AdminCalendarResponse(
        month=month, year=year,
        days=[AdminDayInfo(**d) for d in build_admin_calendar(db, month, year)],
    )


# req 121 — bloquear día
@router.post("/blocks", response_model=BlockedDayRead, status_code=201)
def block_day(
    payload: BlockedDayCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    if db.query(BlockedDay).filter(BlockedDay.blocked_date == payload.blocked_date).first():
        raise HTTPException(400, "Ese día ya está bloqueado")
    b = BlockedDay(blocked_date=payload.blocked_date, reason=payload.reason)
    db.add(b); db.commit(); db.refresh(b)
    return b


@router.delete("/blocks/{block_id}")
def unblock_day(
    block_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    b = db.query(BlockedDay).get(block_id)
    if not b: raise HTTPException(404, "No encontrado")
    db.delete(b); db.commit()
    return {"message": "Día desbloqueado"}


@router.get("/blocks", response_model=list[BlockedDayRead])
def list_blocks(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return db.query(BlockedDay).order_by(BlockedDay.blocked_date).all()
