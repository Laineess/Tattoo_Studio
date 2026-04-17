"""
app/api/endpoints/gallery.py
Galería — req 16-17, 26-45, 126-133
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.deps import get_db, require_admin
from app.core.config import settings
from app.models.user import User
from app.models.gallery import GalleryItem, TattooStyle, TattooSize, BodyZone
from app.schemas.gallery import (
    GalleryItemRead, GalleryItemUpdate, GalleryListResponse,
)
from app.services.images import generate_thumbnail, validate_image

import os
from pathlib import Path
import secrets


router = APIRouter(prefix="/gallery", tags=["gallery"])


# ── Público: listar con filtros + paginación ─────────
@router.get("", response_model=GalleryListResponse)
def list_gallery(
    db: Session = Depends(get_db),
    style:     Optional[TattooStyle] = None,   # req 31
    size:      Optional[TattooSize]  = None,   # req 32
    body_zone: Optional[BodyZone]    = None,   # req 17, 33
    featured:  Optional[bool]        = None,   # req 131
    sort:      str = Query("recent", pattern="^(recent|popular)$"),  # req 38-39
    page:      int = Query(1, ge=1),
    limit:     int = Query(20, ge=1, le=50),   # req 36
):
    q = db.query(GalleryItem).filter(GalleryItem.is_active.is_(True))

    if style:     q = q.filter(GalleryItem.style     == style)
    if size:      q = q.filter(GalleryItem.size      == size)
    if body_zone: q = q.filter(GalleryItem.body_zone == body_zone)
    if featured is not None: q = q.filter(GalleryItem.is_featured == featured)

    q = q.order_by(desc(GalleryItem.views) if sort == "popular" else desc(GalleryItem.created_at))

    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()

    return GalleryListResponse(
        items=[GalleryItemRead.model_validate(i) for i in items],
        total=total,
        page=page,
        pages=(total + limit - 1) // limit,
        has_more=(page * limit) < total,
    )


@router.get("/{item_id}", response_model=GalleryItemRead)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(GalleryItem).filter(GalleryItem.id == item_id, GalleryItem.is_active.is_(True)).first()
    if not item:
        raise HTTPException(404, "Imagen no encontrada")
    item.views += 1     # tracking para "más vistos"
    db.commit()
    return item


# ── Admin: upload múltiple — req 126-128 ────────────
@router.post("/upload", response_model=List[GalleryItemRead], status_code=201)
async def upload_gallery(
    style:     TattooStyle = Form(...),
    size:      TattooSize  = Form(...),
    body_zone: BodyZone    = Form(...),
    artist_id: Optional[int] = Form(None),
    is_featured: bool = Form(False),
    alt_text:  Optional[str] = Form(None),
    files:     List[UploadFile] = File(...),   # múltiples
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    out: List[GalleryItem] = []
    gallery_dir = Path(settings.upload_dir) / "gallery"
    gallery_dir.mkdir(parents=True, exist_ok=True)

    for upl in files:
        content = await upl.read()
        ok, msg = validate_image(upl.filename, content)
        if not ok:
            raise HTTPException(400, f"{upl.filename}: {msg}")

        ext = Path(upl.filename).suffix.lower()
        name = f"{secrets.token_hex(12)}{ext}"
        final_path = gallery_dir / name
        final_path.write_bytes(content)

        thumb_rel = generate_thumbnail(final_path)   # req 133

        item = GalleryItem(
            image_url     = f"/uploads/gallery/{name}",
            thumbnail_url = f"/uploads/{thumb_rel}",
            style         = style,
            size          = size,
            body_zone     = body_zone,
            artist_id     = artist_id,
            is_featured   = is_featured,
            alt_text      = alt_text or f"Tatuaje {style.value} en {body_zone.value}",
        )
        db.add(item)
        out.append(item)

    db.commit()
    for i in out: db.refresh(i)
    return out


# ── Admin: actualizar — req 130 ──────────────────────
@router.put("/{item_id}", response_model=GalleryItemRead)
def update_item(
    item_id: int,
    payload: GalleryItemUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    item = db.query(GalleryItem).filter(GalleryItem.id == item_id).first()
    if not item:
        raise HTTPException(404, "Imagen no encontrada")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


# ── Admin: borrar — req 129 ──────────────────────────
@router.delete("/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    item = db.query(GalleryItem).filter(GalleryItem.id == item_id).first()
    if not item:
        raise HTTPException(404, "Imagen no encontrada")
    # Soft delete
    item.is_active = False
    db.commit()
    return {"message": "Imagen eliminada"}
