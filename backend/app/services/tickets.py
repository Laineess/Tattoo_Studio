"""
app/services/tickets.py
Generador de número de ticket legible — req 89
"""
import secrets
import string
from datetime import datetime


def generate_ticket() -> str:
    """Ejemplo: TS-260416-7K3M"""
    today   = datetime.now().strftime("%y%m%d")
    suffix  = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    return f"TS-{today}-{suffix}"
