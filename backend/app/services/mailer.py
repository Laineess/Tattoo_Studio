"""
app/services/mailer.py
Envío de correos transaccionales — req 91-92, 141-145, 149-150
"""
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional
from jinja2 import Template

from app.core.config import settings


# ── Templates embebidos (se pueden mover a /templates/ si se desea personalizar HTML) ──
TEMPLATES = {
    "quote_received": {
        "subject": "✅ Tu solicitud fue recibida — Ticket {{ ticket }}",
        "body": """\
Hola {{ name }},

Recibimos tu solicitud de tatuaje. Estos son los detalles:

 • Ticket: {{ ticket }}
 • Estilo: {{ style }} · Tamaño: {{ size }} · Zona: {{ zone }}
 • Fecha tentativa: {{ date }}
 • Precio estimado: {{ price }}

El artista revisará tu solicitud y te confirmará pronto por este medio.

Gracias,
{{ studio }}
""",
    },
    "quote_approved": {
        "subject": "🎉 Tu cita fue aprobada — {{ ticket }}",
        "body": """\
¡Hola {{ name }}!

Tu cita para el tatuaje fue APROBADA ✅

 • Fecha: {{ date }} · Turno: {{ slot }}
 • Precio final: {{ price }}
 • Ticket: {{ ticket }}

{% if deposit_required %}
Para confirmar tu cita necesitamos el anticipo:
👉 {{ deposit_link }}
{% endif %}

Cualquier duda, responde este correo o escríbenos al WhatsApp.

{{ studio }}
""",
    },
    "quote_rejected": {
        "subject": "Sobre tu solicitud de tatuaje — {{ ticket }}",
        "body": """\
Hola {{ name }},

Lamentablemente no podemos tomar tu solicitud en este momento.

Motivo: {{ reason }}

Si quieres, puedes enviar una nueva solicitud ajustando los detalles.

Saludos,
{{ studio }}
""",
    },
    "reschedule": {
        "subject": "Sugerimos otra fecha para tu cita — {{ ticket }}",
        "body": """\
Hola {{ name }},

Necesitamos reagendar tu cita. Te proponemos:

 • Nueva fecha: {{ new_date }} · Turno: {{ new_slot }}

{{ message }}

Confírmanos por WhatsApp para procesarla.

{{ studio }}
""",
    },
    "reminder_24h": {
        "subject": "⏰ Recordatorio: tu cita es mañana",
        "body": """\
Hola {{ name }},

Te recordamos tu cita mañana {{ date }} ({{ slot }}).

Consejos para que todo salga perfecto:
 • Duerme bien la noche anterior.
 • Come antes de venir (nada de estómago vacío).
 • Hidrátate bien y evita alcohol 24h antes.
 • Usa ropa cómoda que deje accesible la zona del tatuaje.

¡Nos vemos!
{{ studio }}
""",
    },
    "aftercare": {
        "subject": "Cuidados post-tatuaje 🖤",
        "body": """\
Hola {{ name }},

Esperamos que estés feliz con tu nuevo tatuaje. Algunos cuidados:

 • Lava con agua tibia y jabón neutro 2-3 veces al día.
 • Aplica una capa delgada de pomada cicatrizante.
 • Evita sol directo, mar/alberca y ejercicio intenso por 15 días.
 • No rasques ni despegues costras.

Si te encantó la experiencia, nos ayudaría mucho una reseña en Google:
👉 {{ review_link }}

Gracias por confiar en nosotros,
{{ studio }}
""",
    },
    "admin_new_quote": {
        "subject": "🆕 Nueva solicitud — {{ ticket }}",
        "body": """\
Nueva solicitud de cotización:

 • Cliente: {{ name }} ({{ phone }})
 • Email: {{ email }}
 • Tatuaje: {{ style }} · {{ size }} · {{ zone }}
 • Precio estimado: {{ price }}
 • Fecha tentativa: {{ date }}

Revisa en el panel: {{ admin_url }}
""",
    },
    "password_reset": {
        "subject": "Recupera tu contraseña",
        "body": """\
Hola,

Solicitaste restablecer tu contraseña. Usa este enlace:
{{ reset_url }}

Si tú no hiciste esta solicitud, ignora este correo.

{{ studio }}
""",
    },
    "contact_message": {
        "subject": "📩 Nuevo mensaje de contacto",
        "body": """\
Nuevo mensaje desde la web:

De: {{ name }}
Email: {{ email }}
Teléfono: {{ phone }}

Mensaje:
{{ message }}
""",
    },
}


def _render(name: str, ctx: dict) -> tuple[str, str]:
    t = TEMPLATES[name]
    ctx.setdefault("studio", settings.studio_name)
    return Template(t["subject"]).render(**ctx), Template(t["body"]).render(**ctx)


def send_email(
    to: str,
    template: str,
    context: dict,
    reply_to: Optional[str] = None,
) -> bool:
    """Envío SMTP. Retorna True si OK, False si falla."""
    if not settings.smtp_host or not settings.smtp_user:
        print(f"[MAIL-DEV] to={to} template={template} ctx={context}")
        return True

    try:
        subject, body = _render(template, context)
        msg = MIMEMultipart()
        msg["From"]    = f"{settings.smtp_from_name} <{settings.smtp_from_email}>"
        msg["To"]      = to
        msg["Subject"] = subject
        if reply_to:
            msg["Reply-To"] = reply_to
        msg.attach(MIMEText(body, "plain", "utf-8"))

        ctx = ssl.create_default_context()
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_use_tls:
                server.starttls(context=ctx)
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"[MAIL-ERROR] {e}")
        return False
