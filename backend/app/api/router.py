"""
app/api/router.py
Agregador de routers
"""
from fastapi import APIRouter

from app.api.endpoints import (
    auth, gallery, appointments, calendar, uploads, settings, artists, dashboard, webhooks,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(gallery.router)
api_router.include_router(appointments.router)
api_router.include_router(calendar.router)
api_router.include_router(uploads.router)
api_router.include_router(settings.router)
api_router.include_router(artists.router)
api_router.include_router(dashboard.router)
api_router.include_router(webhooks.router)
