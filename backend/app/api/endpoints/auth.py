"""
app/api/endpoints/auth.py
Login, logout, recuperación de contraseña — req 96-98, 103, 105
"""
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_admin
from app.core.security import verify_password, create_access_token, create_refresh_token, hash_password
from app.core.config import settings
from app.models.user import User, UserRole
from app.schemas.auth import (
    LoginRequest, TokenResponse, UserRead, UserCreate,
    PasswordResetRequest, PasswordResetConfirm,
)
from app.services.mailer import send_email


router = APIRouter(prefix="/auth", tags=["auth"])


def _is_locked(user: User) -> bool:
    return user.locked_until is not None and user.locked_until > datetime.utcnow()


@router.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login via OAuth2 form (compatible con /docs)."""
    user = db.query(User).filter(User.email == form.username.lower()).first()
    if not user:
        raise HTTPException(401, "Credenciales inválidas")

    if _is_locked(user):
        raise HTTPException(
            status.HTTP_423_LOCKED,
            f"Cuenta bloqueada. Intenta después de {user.locked_until.isoformat()}",
        )

    if not verify_password(form.password, user.hashed_password):
        # req 98 — bloqueo por 5 intentos fallidos
        user.failed_attempts += 1
        if user.failed_attempts >= settings.max_login_attempts:
            user.locked_until = datetime.utcnow() + timedelta(minutes=settings.login_lock_minutes)
            user.failed_attempts = 0
        db.commit()
        raise HTTPException(401, "Credenciales inválidas")

    if not user.is_active:
        raise HTTPException(403, "Cuenta inactiva")

    user.failed_attempts = 0
    user.locked_until    = None
    user.last_login      = datetime.utcnow()
    db.commit()

    return TokenResponse(
        access_token  = create_access_token(user.id, {"role": user.role.value}),
        refresh_token = create_refresh_token(user.id),
        user = UserRead.model_validate(user),
    )


@router.post("/logout")
def logout(_user: User = Depends(get_current_user)):
    """req 103 — el cliente descarta los tokens."""
    return {"message": "Sesión cerrada"}


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user


# ── Gestión de usuarios (solo admin) ───────────
@router.post("/users", response_model=UserRead, status_code=201)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),   # req 136-137
):
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(400, "Email ya registrado")
    user = User(
        email           = payload.email.lower(),
        hashed_password = hash_password(payload.password),
        full_name       = payload.full_name,
        role            = payload.role,
    )
    db.add(user); db.commit(); db.refresh(user)
    return user


@router.get("/users", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    return db.query(User).all()


# ── Recuperación de contraseña — req 105 ───────
@router.post("/password/request")
def request_password_reset(payload: PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    # No revelamos si el email existe (anti-enumeration)
    if user:
        token = secrets.token_urlsafe(32)
        user.reset_token = token
        user.reset_token_exp = datetime.utcnow() + timedelta(hours=1)
        db.commit()
        reset_url = f"{settings.allowed_origins_list[0]}/admin.html#reset?token={token}"
        send_email(user.email, "password_reset", {"reset_url": reset_url})
    return {"message": "Si el email existe, recibirás un correo con instrucciones."}


@router.post("/password/reset")
def confirm_password_reset(payload: PasswordResetConfirm, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.reset_token == payload.token,
        User.reset_token_exp > datetime.utcnow(),
    ).first()
    if not user:
        raise HTTPException(400, "Token inválido o expirado")
    user.hashed_password = hash_password(payload.password)
    user.reset_token     = None
    user.reset_token_exp = None
    user.failed_attempts = 0
    user.locked_until    = None
    db.commit()
    return {"message": "Contraseña actualizada"}
