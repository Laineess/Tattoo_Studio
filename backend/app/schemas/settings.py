"""
app/schemas/settings.py
"""
from datetime import date
from typing import Optional, List, Dict
from pydantic import BaseModel


class StudioSettingsRead(BaseModel):
    bio:              Optional[str]
    tagline:          Optional[str]
    instagram_url:    Optional[str]
    facebook_url:     Optional[str]
    tiktok_url:       Optional[str]
    whatsapp_number:  Optional[str]
    size_prices:      Dict[str, float]
    style_multipliers: Dict[str, float]
    zone_multipliers: Dict[str, float]
    color_surcharge:  float
    own_design_surcharge: float
    daily_energy_points: int
    size_energy_cost: Dict[str, int]
    min_booking_lead_days: int
    rest_weekdays:    List[int]
    require_deposit:  bool
    deposit_percent:  float

    class Config:
        from_attributes = True


class StudioSettingsUpdate(BaseModel):
    bio:              Optional[str] = None
    tagline:          Optional[str] = None
    instagram_url:    Optional[str] = None
    facebook_url:     Optional[str] = None
    tiktok_url:       Optional[str] = None
    whatsapp_number:  Optional[str] = None
    size_prices:      Optional[Dict[str, float]] = None
    style_multipliers: Optional[Dict[str, float]] = None
    zone_multipliers: Optional[Dict[str, float]] = None
    color_surcharge:  Optional[float] = None
    own_design_surcharge: Optional[float] = None
    daily_energy_points: Optional[int] = None
    size_energy_cost: Optional[Dict[str, int]] = None
    min_booking_lead_days: Optional[int] = None
    rest_weekdays:    Optional[List[int]] = None
    require_deposit:  Optional[bool] = None
    deposit_percent:  Optional[float] = None


class BlockedDayCreate(BaseModel):
    blocked_date: date
    reason: Optional[str] = None


class BlockedDayRead(BaseModel):
    id: int
    blocked_date: date
    reason: Optional[str]

    class Config:
        from_attributes = True


class ContactMessage(BaseModel):
    name:    str
    email:   str
    phone:   Optional[str] = None
    message: str
