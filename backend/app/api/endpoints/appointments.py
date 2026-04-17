"""
app/api/endpoints/appointments.py
Cotizaciones y citas — req 46-95, 106-125
"""
from datetime import datetime, date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from io import BytesIO

from app.core.deps import get_db, require_staff, require_admin
from app.core.config import settings
from app.models.user import User
from app.models.appointment import Appointment, AppointmentStatus, DesignSource, TimeSlot
from app.schemas.appointment import (
    AppointmentCreate, AppointmentRead, AppointmentPublicRead,
    AppointmentStatusUpdate, AppointmentReschedule, AppointmentManualCreate,
    QuotePreview, QuotePreviewResponse,
)
from app.services.pricing import (
    calculate_price, calculate_energy_points, format_price_range, PRICE_DISCLAIMER,
)
from app.services.calendar_service import can_book
from app.services.tickets import generate_ticket
from app.services.mailer import send_email
from app.services.payments import get_gateway


router = APIRouter(prefix="/appointments", tags=["appointments"])


# ══════════════════════════════════════════════
# PÚBLICO
# ══════════════════════════════════════════════

# req 69-71 — cálculo en vivo sin guardar
@router.post("/quote-preview", response_model=QuotePreviewResponse)
def quote_preview(payload: QuotePreview, db: Session = Depends(get_db)):
    pmin, pmax, multi = calculate_price(
        db, payload.style, payload.size, payload.body_zone,
        payload.is_color, payload.design_source,
    )
    pts = calculate_energy_points(db, payload.size)
    return QuotePreviewResponse(
        price_min=pmin, price_max=pmax,
        energy_points=pts,   # el frontend lo usa internamente para pintar el calendario (req 78)
        multi_session=multi,
        formatted=format_price_range(pmin, pmax),
        disclaimer=PRICE_DISCLAIMER + (" Este precio es por una sola sesión." if multi else ""),
    )


# req 88-95 — enviar cotización + crear cita
@router.post("", response_model=AppointmentPublicRead, status_code=201)
def create_appointment(
    payload: AppointmentCreate,
    bg: BackgroundTasks,
    db: Session = Depends(get_db),
):
    pmin, pmax, multi = calculate_price(
        db, payload.style, payload.size, payload.body_zone,
        payload.is_color, payload.design_source,
    )
    pts = calculate_energy_points(db, payload.size)

    if payload.preferred_date:
        ok, reason = can_book(db, payload.preferred_date, pts)
        if not ok:
            raise HTTPException(400, reason)

    appt = Appointment(
        ticket_number     = generate_ticket(),
        client_name       = payload.client_name,
        client_email      = payload.client_email,
        client_phone      = payload.client_phone,
        style             = payload.style,
        size              = payload.size,
        body_zone         = payload.body_zone,
        is_color          = payload.is_color,
        design_source     = payload.design_source,
        description       = payload.description,
        reference_images  = payload.reference_images,
        source_gallery_id = payload.source_gallery_id,
        price_min         = pmin,
        price_max         = pmax,
        multi_session     = multi,
        energy_points     = pts,
        preferred_date    = payload.preferred_date,
        time_slot         = payload.time_slot,
        status            = AppointmentStatus.PENDING,   # req 94
    )
    db.add(appt); db.commit(); db.refresh(appt)

    # req 91-92 — correo al cliente
    bg.add_task(send_email, appt.client_email, "quote_received", {
        "name":   appt.client_name,
        "ticket": appt.ticket_number,
        "style":  appt.style.value,
        "size":   appt.size.value,
        "zone":   appt.body_zone.value,
        "date":   str(appt.preferred_date) if appt.preferred_date else "por confirmar",
        "price":  format_price_range(pmin, pmax),
    })
    # req 143 — correo al admin
    bg.add_task(send_email, settings.studio_email, "admin_new_quote", {
        "name":   appt.client_name,
        "email":  appt.client_email,
        "phone":  appt.client_phone,
        "ticket": appt.ticket_number,
        "style":  appt.style.value,
        "size":   appt.size.value,
        "zone":   appt.body_zone.value,
        "price":  format_price_range(pmin, pmax),
        "date":   str(appt.preferred_date) if appt.preferred_date else "por confirmar",
        "admin_url": f"{settings.allowed_origins_list[0]}/admin.html",
    })

    return appt


# req 89 — consultar ticket públicamente
@router.get("/ticket/{ticket_number}", response_model=AppointmentPublicRead)
def get_by_ticket(ticket_number: str, db: Session = Depends(get_db)):
    appt = db.query(Appointment).filter(Appointment.ticket_number == ticket_number).first()
    if not appt:
        raise HTTPException(404, "Ticket no encontrado")
    return appt


# ══════════════════════════════════════════════
# ADMIN
# ══════════════════════════════════════════════

# req 106-107 — listado con filtros
@router.get("", response_model=List[AppointmentRead])
def list_appointments(
    status: Optional[AppointmentStatus] = None,
    search: Optional[str] = None,            # req 124 — buscador
    from_date: Optional[date] = None,
    to_date:   Optional[date] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_staff),
):
    q = db.query(Appointment)
    if status: q = q.filter(Appointment.status == status)
    if search:
        term = f"%{search}%"
        q = q.filter(or_(
            Appointment.client_name.like(term),
            Appointment.client_email.like(term),
            Appointment.ticket_number.like(term),
        ))
    if from_date: q = q.filter(Appointment.preferred_date >= from_date)
    if to_date:   q = q.filter(Appointment.preferred_date <= to_date)

    return q.order_by(desc(Appointment.created_at)).all()


@router.get("/{appt_id}", response_model=AppointmentRead)
def get_one(appt_id: int, db: Session = Depends(get_db), _: User = Depends(require_staff)):
    appt = db.query(Appointment).get(appt_id)
    if not appt: raise HTTPException(404, "No encontrada")
    return appt


# req 109, 111, 112, 116, 117, 118 — cambios de estado
@router.patch("/{appt_id}", response_model=AppointmentRead)
def update_status(
    appt_id: int,
    payload: AppointmentStatusUpdate,
    bg: BackgroundTasks,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    appt = db.query(Appointment).get(appt_id)
    if not appt: raise HTTPException(404, "No encontrada")

    prev = appt.status
    if payload.status:        appt.status        = payload.status
    if payload.reject_reason: appt.reject_reason = payload.reject_reason
    if payload.admin_notes:   appt.admin_notes   = payload.admin_notes
    if payload.final_price is not None: appt.final_price = payload.final_price
    if payload.deposit_paid is not None: appt.deposit_paid = payload.deposit_paid

    # req 117 — marcar como terminado
    if appt.status == AppointmentStatus.COMPLETED and prev != AppointmentStatus.COMPLETED:
        appt.completed_at = datetime.utcnow()

    db.commit(); db.refresh(appt)

    # req 141-142 — correo de aprobación con link de anticipo
    if appt.status == AppointmentStatus.APPROVED and prev != AppointmentStatus.APPROVED:
        deposit_link = None
        # req 146 — generar checkout si hay pago configurado
        if settings.payment_provider != "none" and appt.final_price:
            # TODO: await gateway en versión async
            pass
        bg.add_task(send_email, appt.client_email, "quote_approved", {
            "name":   appt.client_name,
            "ticket": appt.ticket_number,
            "date":   str(appt.preferred_date),
            "slot":   appt.time_slot.value if appt.time_slot else "por confirmar",
            "price":  format_price_range(appt.price_min, appt.price_max),
            "deposit_required": bool(deposit_link),
            "deposit_link":     deposit_link or "",
        })

    # req 112 — rechazo
    if appt.status == AppointmentStatus.REJECTED and prev != AppointmentStatus.REJECTED:
        bg.add_task(send_email, appt.client_email, "quote_rejected", {
            "name":   appt.client_name,
            "ticket": appt.ticket_number,
            "reason": appt.reject_reason or "No especificado",
        })

    return appt


# req 113-114 — sugerir otra fecha
@router.post("/{appt_id}/reschedule", response_model=AppointmentRead)
def reschedule(
    appt_id: int,
    payload: AppointmentReschedule,
    bg: BackgroundTasks,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    appt = db.query(Appointment).get(appt_id)
    if not appt: raise HTTPException(404, "No encontrada")

    ok, reason = can_book(db, payload.new_date, appt.energy_points)
    if not ok: raise HTTPException(400, reason)

    appt.preferred_date = payload.new_date
    if payload.new_slot: appt.time_slot = payload.new_slot
    appt.status = AppointmentStatus.RESCHEDULED
    db.commit(); db.refresh(appt)

    bg.add_task(send_email, appt.client_email, "reschedule", {
        "name":     appt.client_name,
        "ticket":   appt.ticket_number,
        "new_date": str(payload.new_date),
        "new_slot": payload.new_slot.value if payload.new_slot else "a definir",
        "message":  payload.message or "",
    })
    return appt


# req 122-123 — crear cita manual
@router.post("/manual", response_model=AppointmentRead, status_code=201)
def create_manual(
    payload: AppointmentManualCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    pmin, pmax, multi = calculate_price(
        db, payload.style, payload.size, payload.body_zone,
        payload.is_color, payload.design_source,
    )
    pts = calculate_energy_points(db, payload.size)

    appt = Appointment(
        ticket_number    = generate_ticket(),
        client_name      = payload.client_name,
        client_email     = payload.client_email,
        client_phone     = payload.client_phone,
        style            = payload.style,
        size             = payload.size,
        body_zone        = payload.body_zone,
        is_color         = payload.is_color,
        design_source    = payload.design_source,
        description      = payload.description,
        reference_images = payload.reference_images,
        price_min        = pmin, price_max = pmax, multi_session = multi,
        energy_points    = pts,
        preferred_date   = payload.preferred_date,
        time_slot        = payload.time_slot,
        status           = payload.status,  # APPROVED por default — descuenta puntos
    )
    db.add(appt); db.commit(); db.refresh(appt)
    return appt


# req 125 — export Excel
@router.get("/export/xlsx")
def export_excel(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active; ws.title = "Citas"
    headers = ["Ticket","Cliente","Email","Teléfono","Estilo","Tamaño","Zona",
               "Precio Min","Precio Max","Precio Final","Fecha","Turno","Estado","Creada"]
    ws.append(headers)
    for a in db.query(Appointment).order_by(desc(Appointment.created_at)).all():
        ws.append([
            a.ticket_number, a.client_name, a.client_email, a.client_phone,
            a.style.value, a.size.value, a.body_zone.value,
            a.price_min, a.price_max, a.final_price or "",
            str(a.preferred_date) if a.preferred_date else "",
            a.time_slot.value if a.time_slot else "",
            a.status.value,
            a.created_at.strftime("%Y-%m-%d %H:%M"),
        ])
    buf = BytesIO(); wb.save(buf); buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="citas.xlsx"'},
    )
