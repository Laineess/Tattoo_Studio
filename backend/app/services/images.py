"""
app/services/images.py
Procesamiento de imágenes con Pillow — req 133 (thumbnails)
"""
import os
from pathlib import Path
from typing import Tuple
from PIL import Image

from app.core.config import settings


def generate_thumbnail(
    source_path: str | Path,
    width: int | None = None,
) -> str:
    """
    Crea thumbnail preservando aspecto. Guarda en uploads/thumbnails/.
    Retorna la ruta relativa (para servir por URL).
    """
    source = Path(source_path)
    target_width = width or settings.thumbnail_width

    thumbs_dir = Path(settings.upload_dir) / "thumbnails"
    thumbs_dir.mkdir(parents=True, exist_ok=True)

    target_name = f"thumb_{source.stem}.webp"
    target = thumbs_dir / target_name

    with Image.open(source) as img:
        # RGB si viene con alpha y vamos a webp
        if img.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = bg
        ratio = target_width / img.width
        new_h = int(img.height * ratio)
        img = img.resize((target_width, new_h), Image.LANCZOS)
        img.save(target, "WEBP", quality=82, optimize=True)

    return str(target.relative_to(Path(settings.upload_dir)).as_posix())


def validate_image(
    filename: str,
    content: bytes,
) -> Tuple[bool, str]:
    """Valida extensión y tamaño — req 58-59."""
    ext = Path(filename).suffix.lower()
    if ext not in settings.allowed_exts_list:
        return False, f"Extensión no permitida. Usa: {', '.join(settings.allowed_exts_list)}"
    if len(content) > settings.max_upload_bytes:
        return False, f"Archivo excede {settings.max_upload_size_mb} MB."
    # Magic bytes rápidos
    if not (content[:3] == b"\xff\xd8\xff" or content[:8].startswith(b"\x89PNG\r\n\x1a\n")):
        return False, "El archivo no parece una imagen válida."
    return True, ""
