"""
app/schemas/calendar.py
"""
from datetime import date
from typing import List, Optional
from pydantic import BaseModel


class DayAvailability(BaseModel):
    """Un día en el calendario del cliente — req 79-81"""
    date: date
    status: str             # 'available' | 'tight' | 'full' | 'blocked' | 'past'
    color: str              # 'green' | 'yellow' | 'red' | 'gray'
    selectable: bool
    slots_available: List[str] = []   # ['morning','afternoon'] o [] si día completo
    # Los puntos disponibles NO se envían al cliente (req 73)


class CalendarResponse(BaseModel):
    month:  int
    year:   int
    days:   List[DayAvailability]
    rest_days: List[int]    # días de descanso del artista


class AdminDayInfo(BaseModel):
    """Vista interna del calendario del admin — req 120"""
    date:   date
    points_used: int
    points_total: int
    points_free: int
    appointments: List[int]
    is_blocked:  bool
    is_rest_day: bool


class AdminCalendarResponse(BaseModel):
    month:  int
    year:   int
    days:   List[AdminDayInfo]
