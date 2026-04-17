"""
app/api/endpoints/uploads.py
Upload de imágenes de referencia del cliente — req 57-59
"""
from pathlib import Path
import secrets
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.core.config import settings
from app.services.images import validate_image


router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/reference")
async def upload_reference(file: UploadFile = File(...)):
    content = await file.read()
    ok, msg = validate_image(file.filename, content)
    if not ok:
        raise HTTPException(400, msg)

    refs_dir = Path(settings.upload_dir) / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix.lower()
    name = f"{secrets.token_hex(12)}{ext}"
    (refs_dir / name).write_bytes(content)

    return {"url": f"/uploads/references/{name}", "size": len(content)}
