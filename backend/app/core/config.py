"""
app/core/config.py
Configuración central — usa pydantic-settings para cargar desde .env
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "TattooStudio"
    env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    allowed_origins: str = "http://localhost:5500"

    # DB
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "tattoo_studio"

    # Security
    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    refresh_token_expire_days: int = 7
    max_login_attempts: int = 5
    login_lock_minutes: int = 15

    # Uploads
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 5
    allowed_image_exts: str = ".jpg,.jpeg,.png"
    thumbnail_width: int = 400

    # Puntos de energía
    default_daily_energy_points: int = 100
    min_booking_lead_days: int = 2
    rest_days: str = "6"     # 0=lun … 6=dom, coma-separado

    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "noreply@tattoo.com"
    smtp_from_name: str = "Tattoo Studio"
    smtp_use_tls: bool = True

    # Pagos
    payment_provider: str = "none"
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    mercadopago_access_token: str = ""

    # Estudio
    studio_name: str = "Tattoo Studio"
    studio_email: str = "contacto@tattoo.com"
    studio_phone: str = ""
    studio_whatsapp: str = ""
    studio_address: str = ""
    studio_hours: str = ""
    studio_instagram: str = ""
    studio_facebook: str = ""

    # ── Computed ────────────────────────────
    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def allowed_exts_list(self) -> List[str]:
        return [e.strip().lower() for e in self.allowed_image_exts.split(",")]

    @property
    def rest_days_list(self) -> List[int]:
        return [int(d.strip()) for d in self.rest_days.split(",") if d.strip()]

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
