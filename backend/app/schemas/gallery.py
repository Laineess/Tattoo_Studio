"""
app/schemas/gallery.py
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.gallery import TattooStyle, TattooSize, BodyZone


class GalleryItemBase(BaseModel):
    title:        Optional[str] = None
    description:  Optional[str] = None
    alt_text:     Optional[str] = None
    style:     TattooStyle
    size:      TattooSize
    body_zone: BodyZone
    tags:      List[str] = []
    artist_id: Optional[int] = None
    is_featured: bool = False


class GalleryItemCreate(GalleryItemBase):
    image_url:     str
    thumbnail_url: Optional[str] = None


class GalleryItemUpdate(BaseModel):
    title:       Optional[str] = None
    description: Optional[str] = None
    alt_text:    Optional[str] = None
    style:       Optional[TattooStyle] = None
    size:        Optional[TattooSize]  = None
    body_zone:   Optional[BodyZone]    = None
    tags:        Optional[List[str]]   = None
    artist_id:   Optional[int]         = None
    is_featured: Optional[bool]        = None
    is_active:   Optional[bool]        = None


class GalleryItemRead(GalleryItemBase):
    id: int
    image_url: str
    thumbnail_url: Optional[str]
    views: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class GalleryListResponse(BaseModel):
    items: List[GalleryItemRead]
    total: int
    page:  int
    pages: int
    has_more: bool
