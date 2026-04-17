"""
app/services/payments.py
Abstracción mínima para pagos — req 146-148
Implementaciones reales deben completarse con las APIs reales.
"""
from typing import Optional, Dict, Any
import httpx

from app.core.config import settings


class PaymentGateway:
    """Interfaz base — intercambiable."""
    async def create_checkout(self, amount: float, ticket: str, email: str) -> Dict[str, Any]:
        raise NotImplementedError

    def verify_webhook(self, payload: bytes, signature: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError


class StripeGateway(PaymentGateway):
    async def create_checkout(self, amount: float, ticket: str, email: str) -> Dict[str, Any]:
        if not settings.stripe_secret_key:
            return {"url": None, "error": "Stripe no configurado"}
        url = "https://api.stripe.com/v1/checkout/sessions"
        data = {
            "mode": "payment",
            "line_items[0][price_data][currency]": "mxn",
            "line_items[0][price_data][product_data][name]": f"Anticipo {ticket}",
            "line_items[0][price_data][unit_amount]": str(int(amount * 100)),
            "line_items[0][quantity]": "1",
            "customer_email": email,
            "metadata[ticket]": ticket,
            "success_url": f"{settings.allowed_origins_list[0]}/pago-exitoso?ticket={ticket}",
            "cancel_url":  f"{settings.allowed_origins_list[0]}/pago-cancelado?ticket={ticket}",
        }
        async with httpx.AsyncClient() as client:
            r = await client.post(url, data=data,
                                  auth=(settings.stripe_secret_key, ""), timeout=15)
        if r.status_code == 200:
            return {"url": r.json().get("url"), "session_id": r.json().get("id")}
        return {"url": None, "error": r.text}

    def verify_webhook(self, payload: bytes, signature: str) -> Optional[Dict[str, Any]]:
        # Simplificado — en producción usar stripe SDK con constructEvent
        try:
            import json
            return json.loads(payload.decode())
        except Exception:
            return None


class NullGateway(PaymentGateway):
    async def create_checkout(self, amount: float, ticket: str, email: str) -> Dict[str, Any]:
        return {"url": None, "error": "Pagos desactivados"}
    def verify_webhook(self, payload: bytes, signature: str) -> Optional[Dict[str, Any]]:
        return None


def get_gateway() -> PaymentGateway:
    if settings.payment_provider == "stripe":
        return StripeGateway()
    return NullGateway()
