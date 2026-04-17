"""
app/api/endpoints/settings.py
Configuración editable del estudio — req 74, 134-140
"""
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.core.config import settings as env_settings
from app.models.user import User
from app.schemas.settings import StudioSettingsRead, StudioSettingsUpdate, ContactMessage
from app.services.pricing import get_active_settings
from app.services.mailer import send_email


router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=StudioSettingsRead)
def get_settings(db: Session = Depends(get_db)):
    return get_active_settings(db)


@router.put("", response_model=StudioSettingsRead)
def update_settings(
    payload: StudioSettingsUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    cfg = get_active_settings(db)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(cfg, k, v)
    db.commit(); db.refresh(cfg)
    return cfg


@router.post("/contact")
def contact_message(payload: ContactMessage, bg: BackgroundTasks):
    bg.add_task(send_email, env_settings.studio_email, "contact_message",
                payload.model_dump())
    return {"message": "Mensaje enviado"}
