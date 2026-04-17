"""
app/api/endpoints/webhooks.py
Webhooks de pasarelas de pago — req 146-148
"""
from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models.appointment import Appointment, AppointmentStatus
from app.models.payment import Payment, PaymentStatus, PaymentProvider
from app.services.payments import get_gateway


router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig     = request.headers.get("stripe-signature", "")
    event   = get_gateway().verify_webhook(payload, sig)
    if not event:
        raise HTTPException(400, "Evento inválido")

    event_type = event.get("type", "")
    if event_type == "checkout.session.completed":
        data = event.get("data", {}).get("object", {})
        ticket = data.get("metadata", {}).get("ticket")
        amount = (data.get("amount_total") or 0) / 100
        ref    = data.get("id")

        appt = db.query(Appointment).filter(Appointment.ticket_number == ticket).first()
        if appt:
            db.add(Payment(
                appointment_id = appt.id,
                amount         = amount,
                provider       = PaymentProvider.STRIPE,
                provider_ref   = ref,
                status         = PaymentStatus.COMPLETED,
                raw_response   = data,
            ))
            appt.deposit_paid = True
            appt.status       = AppointmentStatus.CONFIRMED    # req 147
            db.commit()

    return {"ok": True}
