"""
app/services/pricing.py
Cálculo de precio estimado (req 66-71, 75) y puntos de energía (req 72-73)
"""
from typing import Tuple
from sqlalchemy.orm import Session

from app.models.settings import StudioSettings
from app.models.gallery import TattooStyle, TattooSize, BodyZone
from app.models.appointment import DesignSource


# ── Defaults (si no hay configuración en DB) ─────────────
DEFAULT_SIZE_PRICES = {
    "pequeño": 800.0,
    "mediano": 1800.0,
    "grande":  4000.0,
    "extra":   8000.0,
}
DEFAULT_STYLE_MULTIPLIERS = {
    "blackwork":      1.0,
    "realismo":       1.4,
    "geometrico":     1.1,
    "tradicional":    1.0,
    "acuarela":       1.3,
    "fineline":       1.2,
    "neotradicional": 1.2,
    "japones":        1.3,
}
DEFAULT_ZONE_MULTIPLIERS = {
    "brazo":       1.0,
    "antebrazo":   1.0,
    "hombro":      1.1,
    "espalda":     1.3,
    "pecho":       1.2,
    "costillas":   1.4,  # req 68 — difícil
    "abdomen":     1.2,
    "pierna":      1.0,
    "muslo":       1.0,
    "pantorrilla": 1.0,
    "pie":         1.2,
    "mano":        1.3,
    "cuello":      1.5,
    "cabeza":      1.6,
    "cara":        1.7,
}
DEFAULT_SIZE_ENERGY = {
    "pequeño": 20,
    "mediano": 40,
    "grande":  70,
    "extra":   100,   # toma el día completo
}
DEFAULT_COLOR_SURCHARGE = 200.0
DEFAULT_OWN_DESIGN_SURCHARGE = 0.0
DEFAULT_PRICE_RANGE_PCT = 0.20   # ±20% para rango "min-max"
MULTI_SESSION_THRESHOLD_HOURS = 4   # si excede, avisa multi-sesión


def get_active_settings(db: Session) -> StudioSettings:
    """Obtiene settings o crea la fila singleton con defaults."""
    settings = db.query(StudioSettings).first()
    if not settings:
        settings = StudioSettings(
            size_prices=DEFAULT_SIZE_PRICES,
            style_multipliers=DEFAULT_STYLE_MULTIPLIERS,
            zone_multipliers=DEFAULT_ZONE_MULTIPLIERS,
            color_surcharge=DEFAULT_COLOR_SURCHARGE,
            own_design_surcharge=DEFAULT_OWN_DESIGN_SURCHARGE,
            daily_energy_points=100,
            size_energy_cost=DEFAULT_SIZE_ENERGY,
            min_booking_lead_days=2,
            rest_weekdays=[6],
            require_deposit=False,
            deposit_percent=30.0,
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


def calculate_price(
    db: Session,
    style: TattooStyle,
    size: TattooSize,
    body_zone: BodyZone,
    is_color: bool = False,
    design_source: DesignSource = DesignSource.ARTIST,
) -> Tuple[float, float, bool]:
    """
    Retorna (price_min, price_max, multi_session).
    req 66-71, 75.
    """
    cfg = get_active_settings(db)

    size_prices   = cfg.size_prices       or DEFAULT_SIZE_PRICES
    style_mults   = cfg.style_multipliers or DEFAULT_STYLE_MULTIPLIERS
    zone_mults    = cfg.zone_multipliers  or DEFAULT_ZONE_MULTIPLIERS

    base   = size_prices.get(size.value, 0.0)          # req 66
    base  *= style_mults.get(style.value, 1.0)          # req 67
    base  *= zone_mults.get(body_zone.value, 1.0)       # req 68
    if is_color:
        base += cfg.color_surcharge or DEFAULT_COLOR_SURCHARGE
    if design_source == DesignSource.OWN:
        base += cfg.own_design_surcharge or DEFAULT_OWN_DESIGN_SURCHARGE

    # Redondeo a múltiplos de 50 MXN
    def round_50(x: float) -> float:
        return round(x / 50) * 50

    price_min = round_50(base * (1 - DEFAULT_PRICE_RANGE_PCT))
    price_max = round_50(base * (1 + DEFAULT_PRICE_RANGE_PCT))

    # req 75 — multi-sesión si pasa de cierto umbral (tamaño extra/espalda grande, etc.)
    multi_session = size == TattooSize.EXTRA or base >= 10000

    return float(price_min), float(price_max), multi_session


def calculate_energy_points(db: Session, size: TattooSize) -> int:
    """req 72 — puntos según tamaño (interno)."""
    cfg = get_active_settings(db)
    table = cfg.size_energy_cost or DEFAULT_SIZE_ENERGY
    return int(table.get(size.value, 50))


def format_price_range(price_min: float, price_max: float) -> str:
    """req 69 — formateo '$1,500 - $2,000 MXN'"""
    return f"${price_min:,.0f} - ${price_max:,.0f} MXN"


# req 70 — texto aproximado
PRICE_DISCLAIMER = (
    "Este costo es aproximado y puede variar según detalles finales del diseño "
    "y complejidad real de la sesión. El artista confirmará el precio definitivo."
)
