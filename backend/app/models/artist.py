"""
app/models/artist.py
"""
from sqlalchemy import String, Text, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.gallery import GalleryItem


class Artist(Base, TimestampMixin):
    __tablename__ = "artists"

    name:           Mapped[str]  = mapped_column(String(150), nullable=False)
    slug:           Mapped[str]  = mapped_column(String(150), unique=True, index=True, nullable=False)
    specialty:      Mapped[str]  = mapped_column(String(150), nullable=True)
    bio:            Mapped[str]  = mapped_column(Text, nullable=True)
    photo_url:      Mapped[str]  = mapped_column(String(500), nullable=True)
    instagram:      Mapped[str]  = mapped_column(String(255), nullable=True)
    facebook:       Mapped[str]  = mapped_column(String(255), nullable=True)

    # Requerimiento 23-24: zonas desactivadas
    disabled_body_zones: Mapped[list] = mapped_column(JSON, default=list)

    is_active:      Mapped[bool] = mapped_column(Boolean, default=True)

    gallery_items: Mapped[List["GalleryItem"]] = relationship(back_populates="artist")
