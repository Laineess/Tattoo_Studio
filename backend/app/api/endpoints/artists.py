"""
app/api/endpoints/artists.py
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.deps import get_db, require_admin
from app.models.user import User
from app.models.artist import Artist
from app.schemas.artist import ArtistCreate, ArtistUpdate, ArtistRead


router = APIRouter(prefix="/artists", tags=["artists"])


@router.get("", response_model=List[ArtistRead])
def list_artists(db: Session = Depends(get_db)):
    return db.query(Artist).filter(Artist.is_active.is_(True)).all()


@router.get("/{artist_id}", response_model=ArtistRead)
def get_artist(artist_id: int, db: Session = Depends(get_db)):
    a = db.query(Artist).get(artist_id)
    if not a: raise HTTPException(404, "Artista no encontrado")
    return a


@router.post("", response_model=ArtistRead, status_code=201)
def create_artist(
    payload: ArtistCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    if db.query(Artist).filter(Artist.slug == payload.slug).first():
        raise HTTPException(400, "Slug ya existe")
    a = Artist(**payload.model_dump())
    db.add(a); db.commit(); db.refresh(a)
    return a


@router.put("/{artist_id}", response_model=ArtistRead)
def update_artist(
    artist_id: int,
    payload: ArtistUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    a = db.query(Artist).get(artist_id)
    if not a: raise HTTPException(404, "Artista no encontrado")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(a, k, v)
    db.commit(); db.refresh(a)
    return a


@router.delete("/{artist_id}")
def delete_artist(
    artist_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    a = db.query(Artist).get(artist_id)
    if not a: raise HTTPException(404, "Artista no encontrado")
    a.is_active = False
    db.commit()
    return {"message": "Desactivado"}
