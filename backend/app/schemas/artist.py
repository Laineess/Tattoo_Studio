"""
app/schemas/artist.py
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ArtistBase(BaseModel):
    name:      str
    slug:      str
    specialty: Optional[str] = None
    bio:       Optional[str] = None
    photo_url: Optional[str] = None
    instagram: Optional[str] = None
    facebook:  Optional[str] = None
    disabled_body_zones: List[str] = []


class ArtistCreate(ArtistBase):
    pass


class ArtistUpdate(BaseModel):
    name:      Optional[str] = None
    specialty: Optional[str] = None
    bio:       Optional[str] = None
    photo_url: Optional[str] = None
    instagram: Optional[str] = None
    facebook:  Optional[str] = None
    disabled_body_zones: Optional[List[str]] = None
    is_active: Optional[bool] = None


class ArtistRead(ArtistBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
