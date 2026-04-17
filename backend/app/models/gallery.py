"""
app/models/gallery.py
"""
from enum import Enum as PyEnum
from sqlalchemy import String, Text, Boolean, ForeignKey, Integer, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.artist import Artist


class TattooStyle(str, PyEnum):
    BLACKWORK    = "blackwork"
    REALISMO     = "realismo"
    GEOMETRICO   = "geometrico"
    TRADICIONAL  = "tradicional"
    ACUARELA     = "acuarela"
    FINELINE     = "fineline"
    NEOTRADICIONAL = "neotradicional"
    JAPONES      = "japones"


class TattooSize(str, PyEnum):
    PEQUENO  = "pequeño"
    MEDIANO  = "mediano"
    GRANDE   = "grande"
    EXTRA    = "extra"


class BodyZone(str, PyEnum):
    BRAZO      = "brazo"
    ANTEBRAZO  = "antebrazo"
    HOMBRO     = "hombro"
    ESPALDA    = "espalda"
    PECHO      = "pecho"
    COSTILLAS  = "costillas"
    ABDOMEN    = "abdomen"
    PIERNA     = "pierna"
    MUSLO      = "muslo"
    PANTORRILLA = "pantorrilla"
    PIE        = "pie"
    MANO       = "mano"
    CUELLO     = "cuello"
    CABEZA     = "cabeza"
    CARA       = "cara"


class GalleryItem(Base, TimestampMixin):
    __tablename__ = "gallery"

    title:        Mapped[str]         = mapped_column(String(200), nullable=True)
    description:  Mapped[str]         = mapped_column(Text, nullable=True)
    alt_text:     Mapped[str]         = mapped_column(String(255), nullable=True)   # req 41 — SEO

    image_url:    Mapped[str]         = mapped_column(String(500), nullable=False)
    thumbnail_url: Mapped[str]        = mapped_column(String(500), nullable=True)   # req 133

    style:        Mapped[TattooStyle] = mapped_column(Enum(TattooStyle), nullable=False, index=True)
    size:         Mapped[TattooSize]  = mapped_column(Enum(TattooSize), nullable=False, index=True)
    body_zone:    Mapped[BodyZone]    = mapped_column(Enum(BodyZone), nullable=False, index=True)

    tags:         Mapped[list]        = mapped_column(JSON, default=list)

    artist_id:    Mapped[int | None]  = mapped_column(ForeignKey("artists.id"), nullable=True)
    artist:       Mapped["Artist"]    = relationship(back_populates="gallery_items")

    is_featured:  Mapped[bool]        = mapped_column(Boolean, default=False, index=True)  # req 131 — carrusel
    views:        Mapped[int]         = mapped_column(Integer, default=0)                  # req 39 — ordenar por más vistos
    is_active:    Mapped[bool]        = mapped_column(Boolean, default=True)
